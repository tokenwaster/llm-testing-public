import json
import re
import statistics
import time

from . import config

DEFAULT_FIT = (1024.0, 1 / 3)
MIN_SAMPLES = 4
MIN_SPREAD = 3.0
MAX_EXTRAPOLATION = 3
MAX_PEERS = 12
TIGHT_HEADROOM = 0.10

_CACHE: dict = {"stamp": None, "data": None}


def _theil_sen(points: list[tuple[int, int]]) -> tuple[float, float] | None:
    xs = sorted({x for x, _ in points})
    if len(points) < MIN_SAMPLES or not xs or xs[-1] < MIN_SPREAD * max(xs[0], 1):
        return None
    pts = sorted(points)
    if len(pts) > 80:
        step = len(pts) / 80
        pts = [pts[int(i * step)] for i in range(80)]
    slopes = sorted((y2 - y1) / (x2 - x1)
                    for i, (x1, y1) in enumerate(pts)
                    for x2, y2 in pts[i + 1:] if x2 > x1)
    if not slopes or slopes[len(slopes) // 2] <= 0:
        return None
    b = slopes[len(slopes) // 2]
    rest = sorted(y - b * x for x, y in pts)
    return max(rest[len(rest) // 2], 0.0), b


def rejected_input(attempts) -> int | None:
    for attempt in attempts:
        error = attempt.get("error") or ""
        match = re.search(r"request \((\d{1,9}) tokens\) exceeds the available context size "
                          r"\((\d{1,9}) tokens\)", error)
        if not match:
            match = re.search(r"Input length \((\d{1,9})\) exceeds model's maximum "
                              r"context length \((\d{1,9})\)", error, re.I)
        if match and int(match[1]) > int(match[2]) > 0:
            return int(match[1])
        match = re.search(r"maximum context length is \d+ tokens.*?\((\d{1,9}) of text input,", error)
        if match:
            return int(match[1])
    return None


def _evidence(task_chars: dict[str, int], prompts=None, hashes=None) -> dict:
    from .util import read_json
    root = config.RUNS_DIR
    runs = sorted(p.name for p in root.iterdir() if p.is_dir()) if root.exists() else []
    cleared = config.PRIVATE_DIR / "cleared"
    manifests = sorted(cleared.glob("*/MANIFEST.json")) if root == config.ROOT / "runs" else []
    stamp = (root, tuple(runs), tuple(manifests), tuple(sorted(task_chars.items())),
             tuple(sorted((hashes or {}).items())),
             tuple(sorted((k, hash(v)) for k, v in (prompts or {}).items())))
    if _CACHE["stamp"] == stamp and time.monotonic() - _CACHE.get("at", 0) < 60:
        return _CACHE["data"]
    seen: dict[str, dict[str, list]] = {}
    rejected = {}
    for manifest in manifests:
        for path in manifest.parent.glob("*/*/*/metrics.json"):
            tid = path.parent.name
            if not prompts or tid not in prompts:
                continue
            met = read_json(path, {}) or {}
            count = rejected_input(met.get("attempts") or [])
            if count and met.get("turns") == 1 and _same_prompt(path.parent, prompts[tid]):
                rejected[path.parents[1].name, tid] = count
    proven: dict[str, int] = {}
    meta_max: dict[str, int] = {}
    for run in runs:
        for mdir in (root / run).iterdir():
            if not mdir.is_dir():
                continue
            meta = read_json(mdir / "model_meta.json", {}) or {}
            info = meta.get("model_info") or {}
            mx = info.get("max_context_length")
            if isinstance(mx, int) and mx > 0:
                meta_max[mdir.name] = max(meta_max.get(mdir.name, 0), mx)
            for tdir in mdir.iterdir():
                if tdir.name not in task_chars:
                    continue
                met = read_json(tdir / "metrics.json", {}) or {}
                expected = (hashes or {}).get(tdir.name)
                if expected and met.get("task_hash") != expected:
                    if met.get("task_hash") or not prompts or not _same_prompt(tdir, prompts[tdir.name]):
                        continue
                attempts = met.get("attempts") or []
                if met.get("turns") != 1:
                    if not meta.get("local") or not attempts or not attempts[0].get("tokens_in"):
                        continue
                    attempts = attempts[:1]
                tin = next((a.get("tokens_in") for a in attempts if a.get("tokens_in")), None)
                if not tin:
                    count = rejected_input(met.get("attempts") or [])
                    if count and (not prompts or _same_prompt(tdir, prompts[tdir.name])):
                        rejected[mdir.name, tdir.name] = count
                    continue
                seen.setdefault(mdir.name, {}).setdefault(tdir.name, []).append(int(tin))
                if met.get("status") == "ok":
                    proven[mdir.name] = max(proven.get(mdir.name, 0), int(tin))
    obs = {m: {t: int(statistics.median(v)) for t, v in ts.items()}
           for m, ts in seen.items()}
    data = {"obs": obs, "proven": proven, "meta_max": meta_max, "rejected": rejected,
            "chars": task_chars, "pairs": {}, "peers": {}}
    _CACHE.update(stamp=stamp, data=data, at=time.monotonic())
    return data


def _same_prompt(folder, prompt):
    try:
        with (folder / "transcript.jsonl").open(encoding="utf-8") as stream:
            message = json.loads(stream.readline())["messages"][0]["content"]
        return message in (prompt, prompt + config.ANSWER_INSTRUCTION,
                           prompt + config.CODE_INSTRUCTION, prompt + config.HTML_INSTRUCTION)
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return False


def _catalog() -> dict[str, int]:
    from .catalog import load
    return {mid: e["context"] for mid, e in load().items()
            if isinstance(e.get("context"), int)}


def _catalog_id(model) -> str | None:
    if model.provider == "claude-cli":
        mid = re.sub(r"-\d{8}$", "", model.model)
        return "anthropic/" + re.sub(r"(\d)-(\d)", r"\1.\2", mid)
    if model.provider == "codex-cli":
        return "openai/" + model.model
    if "openrouter.ai" in (model.base_url or ""):
        return model.model
    return None


def _gguf_native(model) -> int:
    try:
        from .gguf import find_gguf, read_meta
        path = find_gguf(getattr(model, "weight_id", model.model))
        if not path:
            return 0
        meta = read_meta(path)
        arch = meta.get("general.architecture")
        return int(meta.get(f"{arch}.context_length") or 0) if arch else 0
    except Exception:
        return 0


def model_max_context(model, ev: dict | None = None,
                      catalog: dict | None = None) -> tuple[int, str]:
    if model.context_length:
        return model.context_length, "yaml context_length"
    if model.local:
        if ev and ev["meta_max"].get(model.name):
            return ev["meta_max"][model.name], "LM Studio"
        native = _gguf_native(model)
        return (native, "GGUF metadata") if native else (0, "")
    cid = _catalog_id(model)
    cl = (catalog if catalog is not None else _catalog()).get(cid) if cid else None
    if cl:
        return cl, ("OpenRouter catalog (API window; the CLI may differ)"
                    if model.is_cli else "OpenRouter catalog")
    return 0, ""


def _pair_fit(ev: dict, mine_name: str, other_name: str):
    memo = ev.setdefault("pairs", {})
    key = (mine_name, other_name)
    if key not in memo:
        mine, other = ev["obs"].get(mine_name, {}), ev["obs"][other_name]
        pts = [(other[t], mine[t]) for t in mine.keys() & other.keys()]
        fit = _theil_sen(pts)
        memo[key] = (fit, max(x for x, _ in pts)) if fit else None
    return memo[key]


def predict_input(model, task_id: str, chars: int, ev: dict,
                  family_of: dict) -> tuple[int, str]:
    obs = ev["obs"]
    mine = obs.get(model.name, {})
    if model.local and task_id in mine:
        return mine[task_id], "observed"
    rejected = ev.get("rejected", {}).get((model.name, task_id))
    if rejected and task_id not in mine:
        return rejected, "provider rejection"
    calculated = ev.get("calculated", {}).get(model.name, {}).get(task_id)
    if model.local and calculated:
        return calculated
    peers = ev["peers"].get(model.name)
    if peers is None:
        peers = ev["peers"][model.name] = sorted(
            (o for o in obs if o != model.name),
            key=lambda o: -len(obs[o].keys() & mine.keys()))
    est = []
    for other in peers:
        if len(est) >= MAX_PEERS:
            break
        if task_id in obs[other]:
            pair = _pair_fit(ev, model.name, other)
            target = obs[other][task_id]
            if pair and target <= MAX_EXTRAPOLATION * pair[1]:
                offset, slope = pair[0]
                estimate = offset + slope * target
                if 0.25 * target <= estimate <= 4 * target:
                    est.append(estimate)
    scaled = int(statistics.median(est)) if est else None
    if task_id in mine and (not scaled or 0.5 <= mine[task_id] / scaled <= 2):
        return mine[task_id], "observed"
    if scaled:
        return scaled, f"scaled from {len(est)} model(s)"
    pts = [(c, v) for t, v in mine.items() if (c := ev["chars"].get(t))]
    fit = _tokenizer_fit(pts, chars)
    basis = "this model's tokenizer"
    if not fit and model.family_name:
        pts = [(c, v) for m, ts in obs.items()
               if family_of.get(m) == model.family_name
               for t, v in ts.items() if (c := ev["chars"].get(t))]
        fit = _tokenizer_fit(pts, chars)
        basis = f"{model.family_name} family tokenizer"
    if not fit and model.local and chars >= 32000:
        same_task = [ts[task_id] for name, ts in obs.items() if task_id in ts
                     and not name.startswith(("codex-cli-", "claude-cli-"))
                     and chars / 8 <= ts[task_id] <= chars * 2]
        if same_task:
            return max(same_task), "largest comparable prompt"
    if not fit:
        fit, basis = DEFAULT_FIT, "chars/3"
    return int(fit[0] + fit[1] * chars), basis


def _tokenizer_fit(points, chars):
    if not points or chars > MAX_EXTRAPOLATION * max(x for x, _ in points):
        return None
    fit = _theil_sen(points)
    return fit if fit and 0.05 <= fit[1] <= 2 else None


def verdict(pin: int, need: int, mx: int, proven: int = 0) -> str:
    if mx:
        if pin > mx:
            return "too-big"
        if need > mx:
            return "no-room"
        if need > mx * (1 - TIGHT_HEADROOM):
            return "tight"
        return "fits"
    if proven and pin <= proven:
        return "fits"
    return "unknown"


VERDICT_TEXT = {"fits": "fits", "tight": "tight",
                "no-room": "input fits, output room cut",
                "too-big": "WON'T FIT", "unknown": "max unknown"}


def source_label(basis):
    if basis in ("observed", "provider rejection"):
        return "Measured"
    if basis.endswith((" (observed)", " (provider rejection)")):
        return "Measured on sibling precision"
    if "GGUF tokenizer" in basis:
        return "Tokenizer-calculated" if "schema estimate" not in basis else "Tokenizer + estimated tools"
    if basis == "largest comparable prompt":
        return "Conservative fallback"
    if basis == "chars/3":
        return "Character fallback"
    return "Statistical fallback"


def plan(models, tasks, *, compute=True) -> dict:
    from .registry import load_models
    from .tasks import load_tasks
    definitions = {t.id: t for t in load_tasks()}
    definitions.update({t.id: t for t in tasks})
    prompts = {tid: t.prompt for tid, t in definitions.items()}
    task_chars = {tid: len(prompt) for tid, prompt in prompts.items()}
    hashes = {tid: getattr(t, "content_hash", "") for tid, t in definitions.items()}
    ev = dict(_evidence(task_chars, prompts, hashes), calculated={})
    catalog = _catalog() if any(not m.local for m in models) else {}
    registry = {m.name: m for m in load_models(include_disabled=True)}
    registry.update({m.name: m for m in models})
    family_of = {m.name: m.family_name for m in registry.values()}
    variants = {}
    for sibling in registry.values():
        group = getattr(sibling, "variant_group", "")
        if sibling.local and group and sibling.enabled:
            variants.setdefault(group, []).append(sibling)
    from .local_tokens import counts
    for m in models:
        if not m.local or not getattr(m, "gguf_file", None):
            continue
        pending = [t for t in tasks if t.id not in ev["obs"].get(m.name, {})
                   and (m.name, t.id) not in ev.get("rejected", {})]
        ev["calculated"][m.name] = counts(m, pending, compute=compute)
    out = {}
    for m in models:
        mx, mx_src = model_max_context(m, ev, catalog)
        proven = ev["proven"].get(m.name, 0)
        rows = {}
        for t in tasks:
            pin, basis = predict_input(m, t.id, task_chars[t.id], ev, family_of)
            for sibling in variants.get(getattr(m, "variant_group", ""), []):
                if sibling.name == m.name or sibling.max_tokens != m.max_tokens:
                    continue
                if t.id not in ev["obs"].get(sibling.name, {}) and (
                        sibling.name, t.id) not in ev.get("rejected", {}):
                    continue
                other, source = predict_input(sibling, t.id, task_chars[t.id], ev, family_of)
                if other > pin or source_label(basis).endswith("fallback"):
                    pin, basis = other, f"{sibling.name} ({source})"
            need = pin + m.max_tokens
            rows[t.id] = {"input": pin, "need": need, "basis": basis, "source": source_label(basis),
                          "verdict": verdict(pin, need, mx, proven)}
        out[m.name] = {"max_context": mx or None, "max_source": mx_src,
                       "proven_input": proven or None,
                       "max_tokens": m.max_tokens, "tasks": rows}
    return out


def tok(n: int) -> str:
    return f"{n:,}" if n < 10_000 else f"{n / 1000:.0f}k"


def describe(row: dict, mx: int | None, loaded: int | None = None) -> str:
    parts = [f"need ~{tok(row['need'])} ({tok(row['input'])} in "
             f"+ output budget)"]
    if loaded:
        parts.append(f"loaded {loaded:,}")
    parts.append(f"max {mx:,}" if mx else "max ?")
    if row.get("basis"):
        parts.append(source_label(row["basis"]))
    return " · ".join(parts) + f" -> {VERDICT_TEXT[row['verdict']]}"
