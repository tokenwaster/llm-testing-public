
import json
import os
import re
import struct
from pathlib import Path

from . import vram

BUDGET_BYTES = vram.default_budget_bytes()
FALLBACK_FULL_CTX = 120_000


def task_windows_from(tasks, max_tokens: int = 32768) \
        -> list[tuple[str, int, int]]:
    out = []
    for t in tasks:
        if getattr(t, "category", "") == "long-context":
            plen = len(t.prompt) // 3
            out.append((t.id, plen + max_tokens + 1024, plen + 2048))
    return sorted(out, key=lambda x: -x[1])

_MODELS_DIR = Path.home() / ".lmstudio" / "models"
_T_FMT = {0: ("B", 1), 1: ("b", 1), 2: ("H", 2), 3: ("h", 2), 4: ("I", 4),
          5: ("i", 4), 6: ("f", 4), 7: ("?", 1), 10: ("Q", 8), 11: ("q", 8),
          12: ("d", 8)}

_meta_cache: dict[tuple, dict] = {}
_file_index: dict[str, Path] | None = None
_index_stamp = None


def _norm(s: str) -> str:
    return "".join(c for c in s if c.isalnum()).lower()


def find_gguf(model_id: str, *, exact=False) -> Path | None:
    global _file_index, _index_stamp
    index = _MODELS_DIR.parent / ".internal" / "model-index-cache.json"
    try:
        stamp = (_MODELS_DIR, index.stat().st_mtime_ns)
    except OSError:
        stamp = None
    if _file_index is None or stamp != _index_stamp or stamp is None:
        candidates = {}
        for path in _MODELS_DIR.rglob("*.gguf"):
            if "mmproj" in path.name.lower():
                continue
            repo = path.parent.name.lower().removesuffix("-gguf")
            for key in (repo, re.sub(r"-it(?=-|$)", "", repo), path.stem):
                candidates.setdefault(_norm(key), set()).add(path)

        try:
            entries = json.loads(index.read_text(encoding="utf-8"))["models"]
        except (OSError, ValueError, TypeError, KeyError):
            entries = []
        aliases = {}
        for item in entries if isinstance(entries, list) else []:
            if not isinstance(item, dict) or item.get("deviceIdentifier"):
                continue
            entry = item.get("entryPoint")
            path = entry.get("absPath") if isinstance(entry, dict) else None
            if not isinstance(path, str) or not path.lower().endswith(".gguf") or "mmproj" in path.lower():
                continue
            for alias in (item.get("indexedModelIdentifier"), item.get("defaultIdentifier"),
                          item.get("originalIndexedModelIdentifier"), *(item.get("autoIdentifiers") or [])):
                if isinstance(alias, str) and alias:
                    aliases.setdefault(alias.lower(), set()).add(Path(path))
        candidates.update(aliases)
        _file_index = {k: next(iter(v)) for k, v in candidates.items() if len(v) == 1}
        _index_stamp = stamp
    if model_id.lower().endswith(".gguf"):
        exact_path = (_MODELS_DIR / model_id).resolve()
        return exact_path if exact_path.is_relative_to(_MODELS_DIR.resolve()) and exact_path.is_file() else None
    path = _file_index.get(model_id.lower())
    if path is None and not exact:
        path = _file_index.get(_norm(model_id.split("/")[-1]))
    return path if path and path.is_file() else None


def read_meta(path: Path) -> dict:
    st = path.stat()
    key = (str(path), st.st_size, st.st_mtime_ns)
    if key in _meta_cache:
        return _meta_cache[key]
    out: dict = {}
    try:
        with open(path, "rb") as f:
            if f.read(4) != b"GGUF":
                return out
            _ver, _nt, n_kv = struct.unpack("<IQQ", f.read(20))

            remaining = os.fstat(f.fileno()).st_size

            def rstr():
                (n,) = struct.unpack("<Q", f.read(8))
                if n > remaining - f.tell():
                    raise ValueError(f"gguf string length {n} past EOF")
                return f.read(n).decode("utf-8", "replace")

            def rval(t):
                if t in _T_FMT:
                    fmt, size = _T_FMT[t]
                    return struct.unpack("<" + fmt, f.read(size))[0]
                if t == 8:
                    return rstr()
                if t == 9:
                    et, cnt = struct.unpack("<IQ", f.read(12))
                    if et in _T_FMT:
                        if cnt > 128:
                            f.seek(_T_FMT[et][1] * cnt, 1)
                            return None
                        return [rval(et) for _ in range(cnt)]
                    if cnt > 4096:
                        raise ValueError(f"gguf array of {cnt} strings")
                    return [rval(et) for _ in range(cnt)]
                raise ValueError(f"gguf type {t}")

            for _ in range(n_kv):
                k = rstr()
                if k.startswith("tokenizer."):
                    break
                (t,) = struct.unpack("<I", f.read(4))
                out[k] = rval(t)
    except (OSError, struct.error, ValueError, OverflowError, MemoryError):
        return {}
    _meta_cache[key] = out
    return out


def nemotron_precision(meta):
    if meta.get("general.architecture") == "nemotron_h_moe":
        return {19: "IQ2_XXS", 39: "NVFP4"}.get(meta.get("general.file_type"))


def _kv_components(path: "Path", meta: dict) -> dict | None:
    arch = meta.get("general.architecture")
    if not arch:
        return None
    p = lambda k, d=None: meta.get(f"{arch}.{k}", d)
    layers, kvh = p("block_count"), p("attention.head_count_kv")
    heads = p("attention.head_count")
    if isinstance(heads, list):
        heads = max(heads, default=0)
    kdim = p("attention.key_length") or (
        (p("embedding_length") // heads) if heads else None)
    vdim = p("attention.value_length") or kdim
    native = p("context_length") or 0
    sliding = p("attention.sliding_window") or 0
    if not (isinstance(layers, int) and 0 < layers <= 4096 and kvh and kdim):
        return None

    heads_by_layer = kvh if isinstance(kvh, list) else [kvh] * layers
    pattern = p("attention.sliding_window_pattern")
    recurrent = p("attention.recurrent_layers")
    interval = p("full_attention_interval", 4 if arch in ("qwen35", "qwen35moe", "qwen3next") else 0)
    if any(not isinstance(mask, list) or len(mask) != layers
           for mask in (heads_by_layer, pattern, recurrent) if mask is not None):
        return None
    if any(type(n) is not int or n < 0 for n in heads_by_layer):
        return None
    if not isinstance(interval, int) or interval < 0:
        return None
    cached = layers - p("nextn_predict_layers", 0) - p("attention.shared_kv_layers", 0)
    if not 0 < cached <= layers:
        return None
    if sliding and pattern is None:
        period = {"gemma3": 6, "gpt-oss": 2, "laguna": 4, "muse-glimmer": 4}.get(arch)
        if period:
            offset = 0 if arch == "laguna" else 1
            pattern = [(i + offset) % period != 0 for i in range(layers)]

    swa_width = (p("attention.key_length_swa") or kdim) + (p("attention.value_length_swa") or vdim)
    state, inner = p("ssm.state_size", 0), p("ssm.inner_size", 0)
    conv = max(0, p("ssm.conv_kernel", 1) - 1) * (inner + 2 * p("ssm.group_count", 0) * state)
    if arch == "dory2":
        kinds = p("layer_pattern", "")
        start, count = p("input_layer_count"), p("recurrent_layer_count")
        if (not isinstance(kinds, str) or len(kinds) != layers or set(kinds) - set("M*-")
                or not isinstance(start, int) or not isinstance(count, int)
                or not (0 <= start < start + count <= layers) or not isinstance(kvh, int)):
            return None
        kinds = kinds[:start] + kinds[start:start + count] * 2 + kinds[start + count:]
        cached = len(kinds)
        recurrent = [kind == "M" for kind in kinds]
        heads_by_layer = [kvh if kind == "*" else 0 for kind in kinds]
        m = p("ssm.householder_count", 1)
        conv = (p("ssm.conv_kernel", 1) - 1) * (m * inner + (m + 1) * p("ssm.group_count", 0) * state)
    per_tok = fixed = 0
    for i in range(cached):
        is_recurrent = recurrent[i] if recurrent is not None else interval and (i + 1) % interval
        if is_recurrent:
            fixed += (state * inner + conv) * 4
            continue
        if sliding and pattern and pattern[i]:
            fixed += heads_by_layer[i] * swa_width * 2 * sliding
        else:
            per_tok += heads_by_layer[i] * (kdim + vdim) * 2
    weights = path.stat().st_size
    quant = nemotron_precision(meta) or (re.split(r"[-.]", path.stem)[-1] if "-" in path.stem else "?")
    return {"weights": weights, "per_tok": per_tok, "fixed": fixed,
            "native": native, "sliding": sliding, "quant": quant}


def footprint(model_id: str) -> dict | None:
    path = find_gguf(model_id)
    if not path:
        return None
    meta = read_meta(path)
    comp = _kv_components(path, meta)
    if not comp:
        return None
    return {"weights_gb": comp["weights"] / 1e9,
            "gguf_bytes": comp["weights"], "arch": meta.get("general.architecture"),
            "kv_per_tok_gb": comp["per_tok"] / 1e9,
            "kv_fixed_gb": comp["fixed"] / 1e9,
            "native_ctx": comp["native"], "quant": comp["quant"]}


def advise(model_id: str, yaml_cap: int = 0, max_tokens: int = 32768,
           task_windows: list[tuple[str, int, int]] | None = None,
           budget_bytes: int | None = None, estimate: dict | None = None) -> dict | None:
    path = find_gguf(model_id)
    if not path:
        return None
    comp = _kv_components(path, read_meta(path))
    if not comp:
        return None
    weights, per_tok, fixed = comp["weights"], comp["per_tok"], comp["fixed"]
    native, sliding, quant = comp["native"], comp["sliding"], comp["quant"]

    budget = BUDGET_BYTES if budget_bytes is None else budget_bytes
    free = budget - weights - fixed
    max_ctx = max(0, free // per_tok) if per_tok else native

    warnings: list[str] = []
    eff = min(max_ctx, native or 10**9, yaml_cap or 10**9)

    tw = task_windows or [("(largest ctx task)", FALLBACK_FULL_CTX,
                           FALLBACK_FULL_CTX)]
    full_need = max(w for _, w, _ in tw)

    def infeasible_at(window: int) -> list[str]:
        return [tid for tid, _, mn in tw if window < mn]

    fails = infeasible_at(eff)
    tier = "estimated input fit" if not fails else \
        (f"{len(fails)}/{len(tw)} context tasks outside estimated GPU fit")

    load_ctx = min(full_need, yaml_cap or full_need, native or full_need)

    if weights > budget:
        warnings.append(
            f"weights alone ({weights / 1e9:.1f} GB) exceed the GPU budget. "
            "LM Studio will select the offload ratio.")
    else:
        auto = estimate["offload"] == "auto" if estimate else load_ctx > max_ctx
        if auto:
            window = estimate["ctx"] if estimate else load_ctx
            warnings.append(
                f"At {window:,} tokens LM Studio may place layers on the CPU. "
                "The requested context stays unchanged.")
        if native and infeasible_at(native) and \
                (not yaml_cap or yaml_cap > native):
            warnings.append(
                f"native context is only {native:,} — long-context tasks "
                f"beyond it need a larger window regardless of VRAM")
        spill_tasks = set(fails) - set(infeasible_at(min(native or 10**9, yaml_cap or 10**9)))
        if spill_tasks:
            warnings.append("tasks that may need partial CPU offload: "
                            + ", ".join(sorted(spill_tasks)))
        if native and native < max_tokens + 2048:
            warnings.append(
                f"native window {native:,} barely exceeds the {max_tokens:,} "
                f"generation budget. Long prompts reduce the available output.")
    return {"quant": quant, "weights_gb": round(weights / 1e9, 1),
            "sliding": bool(sliding), "native_ctx": native,
            "max_ctx": max_ctx, "tier": tier, "estimate": estimate,
            "warnings": warnings, "suggestion": None}
