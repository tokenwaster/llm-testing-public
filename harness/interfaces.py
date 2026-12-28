
import os
from datetime import date

import httpx
import yaml

from . import config

INTERFACES_FILE = config.ROOT / "interfaces.yaml"

MOONSHOT_RATES = {
    "kimi-k3": (3.0, 15.0, 0.30),
    "kimi-k3.1-pro": (2.0, 10.0, 0.20),
    "kimi-k3.1-pro-highspeed": (4.0, 20.0, 0.20),
    "kimi-k3.2-flash": (0.30, 1.20, 0.006),
}


def _moonshot(iface):
    return (iface.get("base_url") or "").rstrip("/") == "https://api.moonshot.ai/v1"

PRESETS = {
    "openrouter": {
        "kind": "openai", "base_url": "https://openrouter.ai/api/v1",
        "key_env": "OPENROUTER_API_KEY",
        "note": "Pricing uses an eligible standard endpoint when available."},
    "ollama-cloud": {
        "kind": "openai", "base_url": "https://ollama.com/v1",
        "key_env": "OLLAMA_API_KEY",
        "note": "Ollama's hosted models (OpenAI-compatible endpoint)"},
    "openai": {
        "kind": "openai", "base_url": "https://api.openai.com/v1",
        "key_env": "OPENAI_API_KEY", "note": "GPT models"},
    "groq": {
        "kind": "openai", "base_url": "https://api.groq.com/openai/v1",
        "key_env": "GROQ_API_KEY", "note": "fast open-weight hosting"},
    "kimi": {
        "kind": "openai", "base_url": "https://api.moonshot.ai/v1",
        "key_env": "MOONSHOT_API_KEY",
        "note": "Kimi / Moonshot first-party (kimi-k3 etc.). Name any model "
                "registered here distinctly from the OpenRouter-routed kimi-* "
                "— the model name is the aggregation key, so a shared name "
                "would pool two different routes into one identity"},
    "anthropic-api": {
        "kind": "anthropic", "base_url": "https://api.anthropic.com",
        "key_env": "ANTHROPIC_API_KEY",
        "note": "Claude via API key (claude-cli models already cover subscription; "
                "codex-cli models ride the ChatGPT subscription the same way)"},
    "custom": {
        "kind": "openai", "base_url": "", "key_env": "",
        "note": "any OpenAI-compatible endpoint"},
}

API_MODEL_TEMPLATE = """\
name: {name}
provider: {provider}
base_url: {base_url}
model: {model_id}
key_env: {key_env}
local: false
stream: {stream}
supports_tools: true
max_tokens: {max_tokens}
{cap_source}temperature: {temperature}
{price_fields}enabled: {enabled}
"""


def load_interfaces() -> list[dict]:
    try:
        data = yaml.safe_load(INTERFACES_FILE.read_text(encoding="utf-8")) or {}
        return list(data.get("interfaces") or [])
    except OSError:
        return []


def save_interfaces(interfaces: list[dict]) -> None:
    doc = yaml.safe_dump({"interfaces": interfaces}, sort_keys=False, allow_unicode=True)
    INTERFACES_FILE.write_text(doc, encoding="utf-8")


MASKED = ("…", "...", "*", "•")


def set_env_key(key_env: str, value: str) -> None:
    key_env = (key_env or "").strip()
    value = (value or "").strip().strip('"').strip("'")
    if not key_env:
        raise ValueError("no env var name given")
    if not value:
        raise ValueError(f"refusing to write an empty {key_env} — a blank save "
                         f"would silently revoke a working key")
    if any(tok in value for tok in MASKED):
        raise ValueError(f"that looks like a masked display value, not a key — "
                         f"{key_env} left unchanged")
    if any(c.isspace() for c in value) or "=" in key_env \
            or any(c.isspace() for c in key_env):
        raise ValueError(f"{key_env}: a key value cannot contain whitespace "
                         f"and the variable name cannot contain '=' — "
                         f"left unchanged")
    env_file = config.ROOT / ".env"
    raw = env_file.read_text(encoding="utf-8") if env_file.exists() else ""
    crlf = "\r\n" in raw
    lines = raw.replace("\r\n", "\n").split("\n")
    trailing = lines and lines[-1] == ""
    if trailing:
        lines.pop()
    new = f"{key_env}={value}"
    replaced = False
    for i, ln in enumerate(lines):
        if ln.strip().startswith(f"{key_env}="):
            if replaced:
                lines[i] = None
                continue
            lines[i] = new
            replaced = True
    lines = [ln for ln in lines if ln is not None]
    if not replaced:
        lines.append(new)
    body = "\n".join(lines) + "\n"
    env_file.write_text(body.replace("\n", "\r\n") if crlf else body,
                        encoding="utf-8")
    os.environ[key_env] = value


def key_status(key_env: str | None) -> bool:
    return bool(key_env and os.environ.get(key_env))


def list_remote_models(iface: dict) -> list[dict]:
    base = (iface.get("base_url") or "").rstrip("/")
    if not base:
        raise RuntimeError("interface has no base_url")
    key = os.environ.get(iface.get("key_env") or "")
    if iface.get("kind") == "anthropic":
        headers = {"x-api-key": key or "", "anthropic-version": "2023-06-01"}
        url = f"{base}/v1/models"
    else:
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        url = f"{base}/models"
    try:
        resp = httpx.get(url, headers=headers, timeout=20)
    except httpx.HTTPError as e:
        raise RuntimeError(f"cannot reach {base}: {e}") from e
    if resp.status_code in (401, 403):
        raise RuntimeError(f"auth failed — check {iface.get('key_env')} in .env")
    if resp.status_code != 200:
        raise RuntimeError(f"HTTP {resp.status_code}: {resp.text[:200]}")
    out = []
    for e in resp.json().get("data", []):
        mid = e.get("id", "")
        if not mid or "embed" in mid.lower():
            continue
        entry = {"id": mid}
        if _moonshot(iface) and mid in MOONSHOT_RATES:
            entry["in_price"], entry["out_price"], _ = MOONSHOT_RATES[mid]
        pricing = e.get("pricing") or {}
        try:
            if pricing.get("prompt") is not None:
                entry["in_price"] = round(float(pricing["prompt"]) * 1e6, 4)
                entry["out_price"] = round(float(pricing["completion"]) * 1e6, 4)
        except (TypeError, ValueError):
            pass
        out.append(entry)
    return sorted(out, key=lambda m: m["id"])


def endpoint_quants(model_id: str) -> dict[str, str]:
    try:
        r = httpx.get(f"https://openrouter.ai/api/v1/models/{model_id}/endpoints",
                      timeout=15)
        if r.status_code != 200:
            return {}
        return {e.get("provider_name"): e.get("quantization") or "unknown"
                for e in (r.json().get("data") or {}).get("endpoints", [])
                if e.get("provider_name")}
    except (httpx.HTTPError, ValueError):
        return {}


def _endpoint_limits(model_id: str) -> tuple[int | None, bool]:
    """Choose the largest advertised output budget up to the cloud limit."""
    try:
        r = httpx.get(f"https://openrouter.ai/api/v1/models/{model_id}/endpoints",
                      timeout=15)
        r.raise_for_status()
        endpoints = (r.json().get("data") or {}).get("endpoints") or []
        return _limits(endpoints)
    except (httpx.HTTPError, ValueError, TypeError):
        return None, False


def _limits(endpoints):
    routes = [(int(e.get("max_completion_tokens") or 0), e) for e in endpoints
              if e.get("status", 0) == 0 and e.get("service_tier") in (None, "", "standard")]
    highest = max((cap for cap, _ in routes if cap > 0), default=None)
    budget = min(config.CLOUD_MAX_TOKENS, highest) if highest else None
    temperature = any("temperature" in (e.get("supported_parameters") or [])
                      for cap, e in routes if budget is None or cap >= budget)
    return budget, temperature


def add_api_model(iface: dict, model_id: str,
                  in_price: float = 0.0, out_price: float = 0.0,
                  progress=print, enabled: bool = True,
                  name: str | None = None):
    from .discover import _slug, registration_name, same_route
    from .registry import load_models
    models = load_models(config.MODELS_DIR, include_disabled=True)
    if not name:
        existing = next((m for m in models if m.model == model_id
                         and same_route(m, iface["base_url"], local=False)), None)
        if existing:
            progress(f"  = {existing.name}  (already registered, untouched)")
            return None
        name = registration_name(model_id, models, "moonshot" if _moonshot(iface) else "cloud")
    else:
        name = _slug(name)
        if not name or name.startswith((".", "_")):
            raise ValueError("Invalid model name")
        if any(m.name.casefold() == name.casefold() for m in models):
            progress(f"  = {name}  (already registered, untouched)")
            return None
    path = config.MODELS_DIR / f"{name}.yaml"
    if path.exists():
        progress(f"  = {name}  (already registered, untouched)")
        return None
    router = (iface.get("base_url") or "").rstrip("/") == "https://openrouter.ai/api/v1"
    automatic = not in_price and not out_price
    if _moonshot(iface) and model_id in MOONSHOT_RATES:
        inp, out, cached = MOONSHOT_RATES[model_id]
        if not automatic:
            inp, out = in_price, out_price
        try:
            listed = any(row["id"] == model_id for row in list_remote_models(iface))
        except RuntimeError:
            listed = False
        if not listed:
            enabled = False
            progress("Saved disabled. Check Moonshot access before enabling in Model registry.")
        entry = dict(name=name, provider="openai", base_url=iface["base_url"], model=model_id,
                     key_env=iface.get("key_env"), local=False, stream=True, supports_tools=True,
                     max_tokens=config.CLOUD_MAX_TOKENS, context_length=1048576, temperature=None,
                     sampling_settable=False, sampling_unsettable_reason=(
                         "Moonshot fixes temperature at 1.0, top_p at 0.95 and both penalties at zero."),
                     sampling_source="https://platform.kimi.ai/docs/api/models-overview",
                     pricing=dict(input_per_mtok=inp, output_per_mtok=out,
                                  cache_read_per_mtok=cached, cache_write_per_mtok=inp),
                     pricing_asof="2026-12-26", family="Kimi", enabled=enabled)
        with path.open("x", encoding="utf-8") as stream:
            yaml.safe_dump(entry, stream, default_flow_style=None, sort_keys=False, width=1000)
        progress(f"  + {name}  ({model_id} via Moonshot)")
        return path
    direct = {"https://api.openai.com/v1": "codex-cli",
              "https://api.anthropic.com": "claude-cli"}.get((iface.get("base_url") or "").rstrip("/"))
    reference = next((m for m in models if direct and m.provider == direct
                      and m.model == model_id and m.pricing_set), None)
    if automatic and not router and not direct:
        try:
            hit = next((e for e in list_remote_models(iface)
                        if e.get("id") == model_id), None)
            if hit and hit.get("in_price") is not None:
                in_price, out_price = hit["in_price"], hit["out_price"]
                progress(f"    price from {iface.get('name')} catalog: "
                         f"{in_price}/{out_price} per Mtok")
        except (RuntimeError, Exception):
            pass
    kind = iface.get("kind") or "openai"
    max_tokens, cap_source = config.CLOUD_MAX_TOKENS, ""
    temperature = "null" if direct else "0.2"
    if router:
        if automatic:
            from .prices import endpoint_url, endpoints, quote
            from .registry import Model
            try:
                response = httpx.get(endpoint_url(model_id), timeout=15)
                response.raise_for_status()
                routes = endpoints(model_id, response.json().get("data"))
            except (httpx.HTTPError, ValueError, AttributeError):
                routes = []
            cap, supports_temperature = _limits(routes)
        else:
            cap, supports_temperature = _endpoint_limits(model_id)
        if not supports_temperature:
            temperature = "null"
        if cap and cap < max_tokens:
            max_tokens = cap
            cap_source = (f"max_tokens_cap_source: https://openrouter.ai/api/v1/"
                          f"models/{model_id}/endpoints\n")
            progress(f"    completion cap {cap:,} (highest advertised endpoint limit)")
    price_fields = f"pricing: {{ input_per_mtok: {in_price or 0}, output_per_mtok: {out_price or 0} }}\n"
    if direct and automatic:
        if reference:
            line = yaml.safe_dump(reference.pricing, default_flow_style=True, sort_keys=False, width=1000).strip()
            price_fields = f"pricing: {line}\n"
            progress(f"    API rates from the exact model match {reference.name}")
        else:
            price_fields = ""
            progress("    price unavailable. Set verified API rates on Backend before testing.")
    if router and automatic:
        model = Model(name=name, model=model_id, provider="openai", base_url=iface["base_url"],
                      temperature=None if temperature == "null" else 0.2, max_tokens=max_tokens)
        result = quote(model, routes)
        if result:
            tag, rates = result
            line = yaml.safe_dump(rates, default_flow_style=True, sort_keys=False, width=1000).strip()
            price_fields = f'pricing: {line}\npricing_endpoint: "{tag}"\n'
            progress(f"    estimated rates from {tag} for {max_tokens:,} output tokens")
        else:
            price_fields = ""
            progress("    no verified endpoint price available")
    if price_fields:
        asof = date.today().isoformat()
        if direct and automatic and reference:
            source = yaml.safe_load((config.MODELS_DIR / reference.source_file).read_bytes())
            asof = source.get("pricing_asof")
        if asof:
            price_fields += f"pricing_asof: {asof}\n"
    content = API_MODEL_TEMPLATE.format(
        max_tokens=max_tokens, cap_source=cap_source, temperature=temperature,
        interface=iface.get("name", "?"), name=name,
        provider="anthropic" if kind == "anthropic" else "openai",
        base_url=iface.get("base_url", ""), model_id=model_id,
        key_env=iface.get("key_env") or "null",
        stream="true" if kind != "anthropic" else "false",
        price_fields=price_fields, enabled=str(enabled).lower())
    with path.open("x", encoding="utf-8") as stream:
        stream.write(content)
    progress(f"  + {name}  ({model_id} via {iface.get('name')})")
    return path
