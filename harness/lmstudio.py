
import json
import os
import re
import shutil
from datetime import datetime, timezone
from itertools import chain, islice
from pathlib import Path

import httpx

from .util import now_ms, read_json, run_capped

LOAD_TIMEOUT_S = 900
UNLOAD_TIMEOUT_S = 120

SERVER_LOG_DIR = Path.home() / ".lmstudio" / "server-logs"
_REQ_MARK = "Received request: POST to /v1/chat/completions with body {"
_TS_LINE = re.compile(r"^\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]")
_LOG_READ_CAP = 64 * 1024 * 1024


def lms_exe() -> str | None:
    p = shutil.which("lms")
    if p:
        return p
    cand = Path.home() / ".lmstudio" / "bin" / "lms.exe"
    return str(cand) if cand.exists() else None


def _api_root(base_url: str) -> str:
    base = (base_url or "http://localhost:1234/v1").rstrip("/")
    return base[:-3] if base.endswith("/v1") else base


def model_states(base_url: str, key_env: str | None = None) -> dict[str, str] | None:
    key = os.environ.get(key_env) if key_env else None
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    try:
        resp = httpx.get(f"{_api_root(base_url)}/api/v0/models",
                         headers=headers, timeout=3)
        if resp.status_code != 200:
            return None
        return {e["id"]: e.get("state", "not-loaded")
                for e in resp.json().get("data", [])
                if e.get("type") in ("llm", "vlm", None)}
    except (httpx.HTTPError, ValueError, KeyError):
        return None


def model_info(base_url: str, key_env: str | None, model_id: str) -> dict | None:
    key = os.environ.get(key_env) if key_env else None
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    try:
        resp = httpx.get(f"{_api_root(base_url)}/api/v0/models",
                         headers=headers, timeout=3)
        if resp.status_code != 200:
            return None
        for e in resp.json().get("data", []):
            if e.get("id") == model_id:
                return {k: e.get(k) for k in
                        ("quantization", "arch", "max_context_length",
                         "compatibility_type", "publisher")}
    except (httpx.HTTPError, ValueError):
        pass
    return None


def log_offsets():
    try:
        return {p: p.stat().st_size for p in SERVER_LOG_DIR.glob("*/*.log")}
    except OSError:
        return None


def load_evidence(offsets, path):
    """Accept only one newly logged load, tied to the exact file."""
    if offsets is None:
        return {}
    chunks = []
    try:
        ends = log_offsets()
        if ends is None:
            return {}
        for p, end in ends.items():
            start = offsets.get(p, 0)
            if not 0 <= end - start <= 2**20:
                return {}
            if end != start:
                with p.open("rb") as f:
                    f.seek(start)
                    chunks.append(f.read(end-start).decode(errors="replace"))
    except OSError:
        return {}
    if len(chunks) != 1:
        return {}
    text = chunks[0]
    loads = list(re.finditer(r"load_model:\s+loading model ['\"]([^'\"]+)['\"]", text))
    if len(loads) != 1 or Path(loads[0][1]) != path:
        return {}
    tail = text[loads[0].end():]
    counts = re.findall(r"offloaded (\d+)/(\d+) layers to GPU\b", tail)
    result = {}
    if len(counts) == 1:
        if any(len(value) > 5 for value in counts[0]):
            return {}
        n, total = map(int, counts[0])
        if 0 <= n <= total and total:
            result.update(gpu_layers=n, total_layers=total,
                          placement="full" if n == total else "partial")
    builds = set(re.findall(r"\bllama\.cpp build[: ]+(\d+)\b", tail))
    if len(builds) == 1:
        result["runtime_build"] = builds.pop()
    return result


def _variant_sdk():
    node = shutil.which("node")
    if not node and os.name == "nt":
        installed = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "nodejs" / "node.exe"
        if installed.is_file():
            node = str(installed)
    root = Path.home() / ".lmstudio" / "extensions" / "plugins" / "lmstudio"
    for plugin in ("js-code-sandbox", "rag-v1"):
        sdk = root / plugin / "node_modules" / "@lmstudio" / "sdk" / "dist" / "index.cjs"
        if node and sdk.is_file():
            return node, str(sdk)
    return None


_LOAD_VARIANT = r"""
const {LMStudioClient} = require(process.argv[1]);
const request = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const client = new LMStudioClient({baseUrl: request.url, apiToken: request.token || undefined});
(async () => {
  const options = {deviceIdentifier: null};
  const estimate = await client.llm.estimateResourcesUsage(request.key, request.config, options);
  if (!request.sizes.includes(estimate.memory.modelBytes)) throw Error('Weight size mismatch');
  const model = await client.llm.load(request.key, {
    ...options, identifier: request.id, config: request.config, verbose: false
  });
  const info = await model.getModelInfo();
  process.stdout.write(JSON.stringify(info), () => process.exit(0));
})().catch(error => {
  const message = String(error.message).replaceAll(request.token || '\0', '[redacted]');
  process.stderr.write(message.slice(0, 300), () => process.exit(1));
});
"""


def _instance_row(info, identifier, pin):
    from .quantization import WeightError
    aliases = {a.casefold() for a in pin["aliases"]}
    key = info.get("modelKey")
    indexed = info.get("indexedModelIdentifier")
    if (info.get("identifier") != identifier or info.get("deviceIdentifier")
            or not isinstance(key, str) or key.casefold() not in aliases
            or not isinstance(indexed, str) or indexed.casefold() not in aliases):
        raise WeightError("Loaded instance does not match the pinned local GGUF")
    quant = info.get("quantization")
    if pin.get("exact_file"):
        if indexed != pin["gguf_file"]:
            raise WeightError("Loaded file differs from the exact GGUF pin")
        if quant is None:
            quant = pin["quantization"]
    return {"key": key, "architecture": info.get("architecture"), "publisher": info.get("publisher"),
            "max_context_length": info.get("maxContextLength"), "quantization": quant,
            "size_bytes": info.get("sizeBytes"), "loaded_instances": [
                {"id": identifier, "config": {"context_length": info.get("contextLength"),
                                               "parallel": info.get("parallel")}}]}


def _loaded_variant(identifier, pin):
    from .quantization import WeightError
    try:
        proc = run_capped([lms_exe(), "ps", "--json"], 10)
        rows = json.loads(proc.stdout) if proc.returncode == 0 else []
        matches = [r for r in rows if r.get("identifier") == identifier]
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        raise WeightError("Cannot inspect loaded LM Studio instances") from exc
    if len(matches) != 1:
        raise WeightError("Missing or ambiguous loaded LM Studio instance")
    return _instance_row(matches[0], identifier, pin)


def _load_variant(model, pin, identifier, context_length, gpu_offload, sdk):
    from .quantization import WeightError, precision
    from .util import child_env
    config = {"contextLength": context_length, "maxParallelPredictions": 1}
    if gpu_offload != "auto":
        config["gpu"] = {"ratio": gpu_offload}
    request = {"key": model.model, "id": identifier, "config": config,
               "url": _api_root(model.base_url).replace("http://", "ws://", 1),
               "token": model.api_key, "sizes": sorted(pin["sizes"])}
    node, module = sdk
    env = child_env()
    for name in ("NODE_OPTIONS", "NODE_PATH", model.key_env):
        env.pop(name, None)
    try:
        proc = run_capped([node, "-e", _LOAD_VARIANT, module], LOAD_TIMEOUT_S,
                          input_bytes=json.dumps(request).encode(), env=env)
        if proc.timed_out:
            raise WeightError("LM Studio variant load timed out")
        if proc.returncode:
            detail = proc.stderr.strip()[:300]
            if model.api_key:
                detail = detail.replace(model.api_key, "[redacted]")
            raise WeightError(f"LM Studio could not load {model.model}: {detail}")
        info = json.loads(proc.stdout)
    except (OSError, json.JSONDecodeError) as exc:
        raise WeightError("Cannot read the LM Studio variant load receipt") from exc
    if not isinstance(info, dict):
        raise WeightError("Invalid LM Studio variant load receipt")
    row = _instance_row(info, identifier, pin)
    if precision(row["quantization"]) != model.quantization or row["size_bytes"] not in pin["sizes"]:
        raise WeightError("LM Studio loaded a different precision or weight size")
    pin["sdk_instance"] = identifier


def verified_info(model, identifier, pin=None):
    """Accept only the specific loaded instance and its recorded precision."""
    from .quantization import WeightError, precision, pinned_path
    path = pinned_path(model)
    if pin is None:
        from .quantization import catalog
        pin = catalog().get(path)
    if not pin:
        raise WeightError("Cannot resolve the registered GGUF file")
    key = os.environ.get(model.key_env or "")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    try:
        response = httpx.get(f"{_api_root(model.base_url)}/api/v1/models", headers=headers, timeout=5)
        response.raise_for_status()
        matches = [row for row in response.json()["models"]
                   if any(i.get("id") == identifier for i in row.get("loaded_instances", []))]
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise WeightError("Cannot verify the loaded LM Studio instance") from exc
    if pin.get("exact_file") and pin.get("sdk_instance") != identifier:
        raise WeightError("Missing SDK receipt for the exact GGUF file")
    if (pin.get("exact_file") or not matches) and pin.get("sdk_instance") == identifier:
        matches = [_loaded_variant(identifier, pin)]
    if len(matches) != 1:
        raise WeightError("Missing or ambiguous loaded LM Studio instance")
    row = matches[0]
    observed = precision(row.get("quantization"))
    aliases = {name.casefold() for name in pin["aliases"]}
    selected = row.get("selected_variant") or row.get("key")
    if not isinstance(selected, str) or selected.casefold() not in aliases:
        raise WeightError("Loaded model key does not match the pinned GGUF")
    if (observed != model.quantization or type(row.get("size_bytes")) is not int
            or row["size_bytes"] not in pin["sizes"]):
        raise WeightError(f"Expected {model.quantization} ({model.gguf_bytes} bytes), "
                          f"loaded {observed or 'unknown'} ({row.get('size_bytes')} bytes)")
    matches = [i for i in row["loaded_instances"] if i.get("id") == identifier]
    if len(matches) != 1:
        raise WeightError("Duplicate loaded instance identifier")
    cfg = matches[0].get("config")
    actual = {}
    if isinstance(cfg, dict):
        for k in ("parallel", "context_length", "eval_batch_size", "num_experts"):
            if type(cfg.get(k)) is int and cfg[k] > 0:
                actual[k] = cfg[k]
        for k in ("flash_attention", "offload_kv_cache_to_gpu"):
            if type(cfg.get(k)) is bool:
                actual[k] = cfg[k]
    return {"actual": actual, "quantization": observed, "arch": row.get("architecture"),
            "max_context_length": row.get("max_context_length"),
            "publisher": row.get("publisher"), "instance": identifier,
            "size_bytes": row["size_bytes"], "weight_verified": True,
            "selected_variant": selected}


def unload_all(progress=print) -> bool:
    exe = lms_exe()
    if not exe:
        return False
    proc = run_capped([exe, "unload", "--all"], UNLOAD_TIMEOUT_S,
                      text=True, encoding="utf-8", errors="replace")
    if proc.timed_out:
        progress("lms unload --all timed out")
        return False
    if proc.returncode != 0:
        progress(f"lms unload failed: {(proc.stderr or proc.stdout).strip()[:200]}")
        return False
    return True


def load_model(model_id: str, progress=print,
               context_length: int = 0, gpu_offload: str = "max", identifier=None,
               model=None, pin=None) -> float | None:
    if pin is not None:
        from .quantization import WeightError
        exact_file = bool(model and model_id == pin.get("gguf_file") == model.gguf_file)
        if (not identifier or model is None or model_id != model.model
                or not (exact_file or model_id.casefold().endswith("@" + model.quantization.casefold()))
                or model_id.casefold() not in {alias.casefold() for alias in pin["aliases"]}):
            raise WeightError("An exact registered model key and instance ID are required")
        sdk = _variant_sdk()
        if exact_file:
            from . import gguf
            from .quantization import pinned_path
            if not sdk or gguf.nemotron_precision(gguf.read_meta(pinned_path(model))) != model.quantization:
                raise WeightError("Exact Nemotron file requires SDK and matching GGUF metadata")
            pin["exact_file"] = True
        if sdk:
            t0 = now_ms()
            _load_variant(model, pin, identifier, context_length, gpu_offload, sdk)
            return now_ms() - t0
        progress("Bundled LM Studio SDK unavailable. Trying only the exact CLI model key.")
    exe = lms_exe()
    if not exe:
        return None
    cmd = [exe, "load", model_id, "--yes", "--parallel", "1"]
    if identifier:
        cmd += ["--identifier", identifier]
    if context_length:
        cmd += ["--context-length", str(context_length)]
    if gpu_offload and gpu_offload != "auto":
        cmd += ["--gpu", gpu_offload]
    t0 = now_ms()
    proc = run_capped(cmd, LOAD_TIMEOUT_S,
                      text=True, encoding="utf-8", errors="replace")
    if proc.timed_out:
        progress(f"lms load {model_id} timed out after {LOAD_TIMEOUT_S}s")
        return None
    if proc.returncode != 0:
        progress(f"lms load failed: {(proc.stderr or proc.stdout).strip()[:200]}")
        return None
    return now_ms() - t0


def received_requests(days: set[str] | None = None) -> list[dict]:
    out: list[dict] = []
    if not SERVER_LOG_DIR.is_dir():
        return out
    for path in sorted(SERVER_LOG_DIR.glob("*/*.log")):
        day = path.name.split(".")[0]
        if days is not None and day not in days:
            continue
        try:
            if path.stat().st_size > _LOG_READ_CAP:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        lines = text.splitlines()
        for i, head in enumerate(lines):
            at = head.find(_REQ_MARK)
            if at < 0:
                continue
            m = _TS_LINE.match(head[:at])
            if not m:
                continue
            depth, buf = 1, ["{"]
            for line in chain([head[at + len(_REQ_MARK):]],
                              islice(lines, i + 1, None)):
                if _TS_LINE.match(line):
                    depth = -1
                    break
                buf.append(line)
                depth += line.count("{") - line.count("}")
                if depth <= 0:
                    break
            if depth != 0:
                continue
            try:
                body = json.loads("\n".join(buf))
            except ValueError:
                continue
            out.append({"ts": datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"),
                        "model": str(body.get("model") or ""), "body": body})
    return out


_SAMPLING_KEYS_SEEN = ("temperature", "top_p", "top_k", "min_p", "top_a", "seed",
                       "repetition_penalty", "presence_penalty",
                       "frequency_penalty")


def _num_eq(a, b) -> bool:
    if a is None or b is None:
        return a is b
    try:
        return abs(float(a) - float(b)) < 1e-9
    except (TypeError, ValueError):
        return a == b


def _match(expected: dict, body: dict) -> list[str]:
    diffs = []
    for k, v in (expected or {}).items():
        if k not in body:
            diffs.append(f"{k}: sent {v}, NOT RECEIVED")
        elif not _num_eq(v, body[k]):
            diffs.append(f"{k}: sent {v}, received {body[k]}")
    for k in _SAMPLING_KEYS_SEEN:
        if k in body and k not in (expected or {}):
            diffs.append(f"{k}: received {body[k]} but never sent — something "
                         f"else is injecting it")
    return diffs


def _sampling_fingerprint(runs_dir) -> str:
    parts = []
    if SERVER_LOG_DIR.is_dir():
        for p in sorted(SERVER_LOG_DIR.glob("*/*.log")):
            try:
                st = p.stat()
            except OSError:
                continue
            parts.append(f"{p.name}:{st.st_size}:{int(st.st_mtime)}")
    newest = 0.0
    n = 0
    if runs_dir.is_dir():
        for p in runs_dir.glob("*/*/*/metrics.json"):
            try:
                newest = max(newest, p.stat().st_mtime)
            except OSError:
                continue
            n += 1
    parts.append(f"runs:{n}:{int(newest)}")
    import hashlib
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:32]


def _sampling_cache_path():
    from . import config
    return config.ROOT / ".lmstudio-sampling.json"


def confirm_sampling(runs_dir=None, models=None, *, runs=None) -> dict:
    from . import config
    canonical = runs_dir is None and models is None and runs is None
    runs_dir = runs_dir or config.RUNS_DIR
    if not canonical:
        return _confirm_sampling_uncached(runs_dir, models, runs=runs)
    fp = _sampling_fingerprint(runs_dir)
    cache = read_json(_sampling_cache_path(), {}) or {}
    if cache.get("fingerprint") == fp:
        return cache.get("result") or {}
    out = _confirm_sampling_uncached(runs_dir, models)
    try:
        from .util import write_json
        write_json(_sampling_cache_path(), {"fingerprint": fp, "result": out})
    except OSError:
        pass
    return out


def _confirm_sampling_uncached(runs_dir, models=None, *, runs=None) -> dict:
    from .registry import load_models
    models = models or load_models(include_disabled=True)
    local = {m.name for m in models if m.local}
    ids = {m.name: m.model for m in models if m.local}
    if not local or not runs_dir.is_dir():
        return {}

    cells = []
    days: set[str] = set()
    if runs is None:
        records = ((p.parents[1].name, p.parent.name, read_json(p, {}))
                   for p in sorted(runs_dir.glob("*/*/*/metrics.json")) if p.parents[1].name in local)
    else:
        records = ((e["model"], e["task"], e) for run in runs for e in run["results"]
                   if e["model"] in local)
    for model, task, d in records:
        used = d.get("sampling_used")
        if used is None:
            continue
        for att in (d.get("attempts") or []):
            t = att.get("t_start")
            if not t:
                continue
            try:
                when = datetime.fromisoformat(t).astimezone().replace(tzinfo=None)
            except ValueError:
                continue
            days.add(when.strftime("%Y-%m-%d"))
            cells.append({"model": model, "task": task, "instance": (d.get("weights") or {}).get("instance"),
                          "when": when, "expected": {**used,
                                                     "max_tokens": d.get("max_tokens")
                                                     if d.get("max_tokens") else None}})
    if not cells:
        return {}
    for c in cells:
        c["expected"] = {k: v for k, v in c["expected"].items() if v is not None}

    logged = [r for r in received_requests(days) if r["model"]]
    by_model: dict[str, list] = {}
    for r in logged:
        by_model.setdefault(r["model"], []).append(r)
    for v in by_model.values():
        v.sort(key=lambda r: r["ts"])

    out: dict[str, dict] = {}
    for c in cells:
        slot = out.setdefault(c["model"], {"confirmed": 0, "mismatched": 0,
                                           "unlogged": 0, "total": 0,
                                           "details": []})
        slot["total"] += 1
        mid = ids.get(c["model"], c["model"])
        keys = [c["instance"]] if c["instance"] else list(dict.fromkeys([mid, mid.split("@")[0]]))
        cand = [r for key in keys for r in by_model.get(key, [])
                if -2 <= (r["ts"] - c["when"]).total_seconds() <= 120]
        if not cand:
            slot["unlogged"] += 1
            continue
        diffs = _match(c["expected"], cand[0]["body"])
        if diffs:
            slot["mismatched"] += 1
            slot["details"].append((c["task"], diffs))
        else:
            slot["confirmed"] += 1
    return out
