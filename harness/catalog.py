import json
import time

from . import config

TTL_S = 24 * 3600
CACHE_FILE = config.ROOT / "watch" / "openrouter_catalog.json"
OPENROUTER = "openrouter.ai"

_MEM: dict = {"at": 0.0, "data": None}


def load(fetch: bool = True) -> dict[str, dict]:
    """OpenRouter model id -> {"context": int|None, "params": [str]|None}.
    Cached on disk for a day; offline falls back to the last cache."""
    if _MEM["data"] is not None and time.time() - _MEM["at"] < 300:
        return _MEM["data"]
    data = None
    try:
        if time.time() - CACHE_FILE.stat().st_mtime < TTL_S:
            data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    if data is None and fetch:
        try:
            import httpx
            r = httpx.get("https://openrouter.ai/api/v1/models", timeout=15)
            r.raise_for_status()
            data = {m["id"]: {"context": m.get("context_length"),
                              "params": m.get("supported_parameters")}
                    for m in r.json().get("data", []) if m.get("id")}
            CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
            CACHE_FILE.write_text(json.dumps(data), encoding="utf-8")
        except Exception:
            data = None
    if data is None:
        try:
            data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
    _MEM["at"], _MEM["data"] = time.time(), data
    return data


def is_openrouter(model) -> bool:
    return OPENROUTER in (getattr(model, "base_url", "") or "")


def route_params(model, fetch: bool = True) -> set[str] | None:
    """Sampling keys at least one provider on the route accepts (requests set
    require_parameters, so only those providers serve them), or None."""
    if getattr(model, "local", False):
        return None
    if not is_openrouter(model):
        return None
    cat = load(fetch)
    entry = cat.get(model.model) or {}
    if entry.get("params") is None and fetch:
        ep = _from_endpoints(model.model)
        if ep:
            entry = cat[model.model] = ep
            try:
                CACHE_FILE.write_text(json.dumps(cat), encoding="utf-8")
            except OSError:
                pass
    params = entry.get("params")
    return None if params is None else set(params)


def _from_endpoints(model_id: str) -> dict | None:
    try:
        import httpx
        r = httpx.get(f"https://openrouter.ai/api/v1/models/{model_id}/endpoints",
                      timeout=15)
        if r.status_code != 200:
            return None
        d = r.json().get("data") or {}
        eps = [e for e in d.get("endpoints") or []
               if e.get("supported_parameters") is not None]
        if not eps:
            return None
        sets = [sorted(e["supported_parameters"]) for e in eps]
        params = set().union(*map(set, sets))
        ctx = min((e.get("context_length") for e in eps if e.get("context_length")),
                  default=None)
        return {"context": ctx, "params": sorted(params), "endpoints": sets}
    except Exception:
        return None


def common_params(model, fetch: bool = True) -> set[str] | None:
    """Keys at least half of the route's endpoints accept. The house default sends
    only these: a key one regional or tiered endpoint offers can leave no endpoint
    the account may use once require_parameters is set (grok-4.6: top_k only on
    a Bedrock region OpenRouter filters out)."""
    if getattr(model, "local", False) or not is_openrouter(model):
        return None
    cat = load(fetch)
    entry = cat.get(model.model) or {}
    if "endpoints" not in entry and fetch:
        ep = _from_endpoints(model.model)
        if ep:
            entry = cat[model.model] = {**entry, **ep}
            try:
                CACHE_FILE.write_text(json.dumps(cat), encoding="utf-8")
            except OSError:
                pass
    sets = entry.get("endpoints")
    if not sets:
        params = entry.get("params")
        return None if params is None else set(params)
    keys = set().union(*map(set, sets))
    return {k for k in keys if sum(k in s for s in sets) * 2 >= len(sets)}
