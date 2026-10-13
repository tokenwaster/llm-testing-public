import json
import re
import statistics
import time

from . import config

DEFAULT_FIT = (1024.0, 1 / 3)
MIN_SAMPLES = 4
MIN_SPREAD = 3.0
MIN_SHARED = 3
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


def _evidence(task_chars: dict[str, int]) -> dict:
    from .util import read_json
    root = config.RUNS_DIR
    runs = sorted(p.name for p in root.iterdir() if p.is_dir()) if root.exists() else []
    stamp = (tuple(runs), tuple(sorted(task_chars.items())))
    if _CACHE["stamp"] == stamp:
        return _CACHE["data"]
    seen: dict[str, dict[str, list]] = {}
    proven: dict[str, int] = {}
    meta_max: dict[str, int] = {}
    for run in runs:
        for mdir in (root / run).iterdir():
            if not mdir.is_dir():
                continue
            info = (read_json(mdir / "model_meta.json", {}) or {}).get("model_info") or {}
            mx = info.get("max_context_length")
            if isinstance(mx, int) and mx > 0:
                meta_max[mdir.name] = max(meta_max.get(mdir.name, 0), mx)
            for tdir in mdir.iterdir():
                if tdir.name not in task_chars:
                    continue
                met = read_json(tdir / "metrics.json", {}) or {}
                if met.get("turns") != 1:
                    continue
                tin = next((a.get("tokens_in") for a in met.get("attempts") or []
                            if a.get("tokens_in")), None)
                if not tin:
                    continue
                seen.setdefault(mdir.name, {}).setdefault(tdir.name, []).append(int(tin))
                if met.get("status") == "ok":
                    proven[mdir.name] = max(proven.get(mdir.name, 0), int(tin))
    obs = {m: {t: int(statistics.median(v)) for t, v in ts.items()}
           for m, ts in seen.items()}
    data = {"obs": obs, "proven": proven, "meta_max": meta_max,
            "chars": task_chars, "pairs": {}, "peers": {}}
    _CACHE["stamp"], _CACHE["data"] = stamp, data
    return data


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
        path = find_gguf(model.model)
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
        memo[key] = _theil_sen(pts) if len(pts) >= MIN_SHARED else None
    return memo[key]


def predict_input(model, task_id: str, chars: int, ev: dict,
                  family_of: dict) -> tuple[int, str]:
    obs = ev["obs"]
    mine = obs.get(model.name, {})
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
            fit = _pair_fit(ev, model.name, other)
            if fit:
                est.append(fit[0] + fit[1] * obs[other][task_id])
    scaled = int(statistics.median(est)) if est else None
    if task_id in mine and (not scaled or 0.5 <= mine[task_id] / scaled <= 2):
        return mine[task_id], "observed"
    if scaled:
        return scaled, f"scaled from {len(est)} model(s)"
    pts = [(c, v) for t, v in mine.items() if (c := ev["chars"].get(t))]
    fit = _theil_sen(pts)
    basis = "this model's tokenizer"
    if not fit and model.family_name:
        pts = [(c, v) for m, ts in obs.items()
               if family_of.get(m) == model.family_name
               for t, v in ts.items() if (c := ev["chars"].get(t))]
        fit = _theil_sen(pts)
        basis = f"{model.family_name} family tokenizer"
    if not fit:
        fit, basis = DEFAULT_FIT, "chars/3"
    return int(fit[0] + fit[1] * chars), basis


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


def plan(models, tasks) -> dict:
    from .registry import load_models
    task_chars = {t.id: len(t.prompt) for t in tasks}
    ev = _evidence(task_chars)
    catalog = _catalog()
    family_of = {m.name: m.family_name for m in load_models(include_disabled=True)}
    family_of.update({m.name: m.family_name for m in models})
    out = {}
    for m in models:
        mx, mx_src = model_max_context(m, ev, catalog)
        proven = ev["proven"].get(m.name, 0)
        rows = {}
        for t in tasks:
            pin, basis = predict_input(m, t.id, task_chars[t.id], ev, family_of)
            need = pin + m.max_tokens
            rows[t.id] = {"input": pin, "need": need, "basis": basis,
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
    return " · ".join(parts) + f" -> {VERDICT_TEXT[row['verdict']]}"
