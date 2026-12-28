
import os
import re
from pathlib import Path

import httpx

from . import config

LMSTUDIO_DEFAULT_URL = "http://localhost:1234/v1"
LMSTUDIO_KEY_ENV = "LMSTUDIO_API_KEY"

LMSTUDIO_TEMPLATE = """\
name: {name}
provider: openai
base_url: {base_url}
model: {model_id}
key_env: {key_env}
local: true
stream: true
supports_tools: true
max_tokens: {max_tokens}
temperature: 0.2
pricing: {{ input_per_mtok: 0, output_per_mtok: 0 }}
enabled: true
"""

CLAUDE_TEMPLATE = """\
name: claude-cli-{alias}
provider: claude-cli
model: {model_id}
local: false
stream: false
supports_tools: false
max_tokens: {max_tokens}
temperature: null
pricing: {{ input_per_mtok: {in_price}, output_per_mtok: {out_price} }}
enabled: {enabled}
"""

CLAUDE_PRICES = {"fable": (10.0, 50.0), "sonnet": (3.0, 15.0),
                 "opus": (5.0, 25.0), "haiku": (1.0, 5.0)}

CLAUDE_MODEL_PRICES = {
    "claude-fable-5-2": (8.0, 40.0),
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-6": (2.0, 10.0),
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-opus-5-6": (4.0, 20.0),
    "claude-opus-5-5": (4.0, 20.0),
}

CLAUDE_MODEL_IDS = {"fable": "claude-fable-5"}


def _slug(model_id: str) -> str:
    base = model_id.split("/")[-1]
    return re.sub(r"[^a-zA-Z0-9._-]+", "-", base).strip("-").lower()


def _endpoint(url):
    from urllib.parse import urlsplit
    parts = urlsplit((url or "").rstrip("/"))
    host = parts.hostname
    if host in ("127.0.0.1", "::1"):
        host = "localhost"
    return parts.scheme, host, parts.port, parts.path


def same_route(model, base_url, *, local):
    url = model.base_url or (LMSTUDIO_DEFAULT_URL if model.local else "")
    return model.local == local and _endpoint(url) == _endpoint(base_url)


def registration_name(model_id, models, suffix):
    """Reserve both registry names and filenames, including disabled models."""
    stem = _slug(model_id)
    if not stem or stem.startswith((".", "_")):
        raise ValueError("Invalid model name")
    used = {m.name.casefold() for m in models}
    used.update(p.stem.casefold() for p in config.MODELS_DIR.glob("*.yaml"))
    if stem not in used:
        return stem
    candidate = f"{stem}-{suffix}"
    i = 2
    while candidate.casefold() in used:
        candidate = f"{stem}-{suffix}-{i}"
        i += 1
    return candidate


def _sync_variants(entries, models, base_url, key, progress):
    import yaml
    from dataclasses import replace
    from . import gguf, quantization as q
    from .registry import _atomic_bytes, infer_family

    catalog = q.catalog()
    aliases = {}
    for path, item in catalog.items():
        for alias in item["aliases"]:
            aliases.setdefault(alias.casefold(), set()).add(path)
    selected = set()
    remaining = []
    for entry in entries:
        mid = entry.get("id")
        if not isinstance(mid, str) or not mid or entry.get("type") == "embedding":
            continue
        hits = aliases.get(mid.casefold(), set())
        if hits:
            selected.update(hits)
        else:
            remaining.append(entry)
    groups = {catalog[p]["variant_group"] for p in selected}
    mine = [m for m in models if same_route(m, base_url, local=True)]
    pinned = {m.gguf_file.casefold() for m in mine if m.gguf_file}
    created = []
    for path, item in sorted(catalog.items()):
        if item["variant_group"] not in groups or item["gguf_file"].casefold() in pinned:
            continue
        quant = item["quantization"]
        alias = next((x for x in sorted(item["aliases"], key=lambda x: (len(x), x))
                      if x.lower().endswith("@" + quant.lower())
                      and len(aliases[x.casefold()]) == 1), None)
        if not alias and item["gguf_file"] in item["aliases"] and gguf.nemotron_precision(gguf.read_meta(path)) == quant:
            alias = item["gguf_file"]
        if not alias:
            progress(f"  ! {path.name}: no unique LM Studio key for {quant}. Skipping.")
            continue
        candidates = [m for m in mine if not m.gguf_file and m.model in item["aliases"]]
        if candidates:
            for existing in candidates:
                target = config.MODELS_DIR / existing.source_file
                try:
                    q.check_pin(replace(existing, model=alias, **q.pin_fields(item)))
                    if len(aliases[existing.model.casefold()]) != 1:
                        raise q.WeightError("Ambiguous existing alias")
                except (q.WeightError, OSError) as exc:
                    progress(f"  ! {existing.name}: {exc}")
                    continue
                raw = target.read_bytes()
                data = yaml.safe_load(raw)
                if data.get("model") != existing.model or data.get("gguf_file"):
                    raise ValueError(f"{existing.name} changed during registration")
                encoded = yaml.safe_dump(q.pin_fields(item), sort_keys=False, width=1000)
                revised, count = re.subn(r"^model:[^\r\n]*", lambda _: "model: " + yaml.safe_dump(
                    alias, default_flow_style=True).splitlines()[0], raw.decode(), flags=re.M)
                content = revised.rstrip() + "\n" + encoded
                if count != 1 or yaml.safe_load(content) != dict(data, model=alias, **q.pin_fields(item)):
                    raise ValueError(f"Cannot safely pin {existing.name}")
                _atomic_bytes(target, content.encode())
                pinned.add(item["gguf_file"].casefold())
                progress(f"  = pinned {existing.name} to {path.name}")
                break
            if item["gguf_file"].casefold() in pinned:
                continue
        base = re.sub(r"[-_.]" + re.escape(quant) + "$", "", path.stem, flags=re.I)
        name = registration_name(base + "-" + quant, models, "local")
        sibling = next((m for m in mine if m.variant_group == item["variant_group"]), None)
        family = infer_family(base)
        settings = dict(name=name, provider="openai", base_url=base_url, model=alias,
                        key_env=LMSTUDIO_KEY_ENV if key else None, local=True, stream=True,
                        supports_tools=True, max_tokens=config.LOCAL_MAX_TOKENS, temperature=.2,
                        pricing=dict(input_per_mtok=0, output_per_mtok=0), enabled=True,
                        family=family, **q.pin_fields(item))
        if sibling:
            settings.update(family=sibling.family or sibling.family_name, temperature=sibling.temperature,
                            key_env=sibling.key_env, stream=sibling.stream,
                            sampling=sibling.sampling, sampling_profiles=sibling.sampling_profiles,
                            sampling_source=sibling.sampling_source, max_tokens=sibling.max_tokens,
                            context_length=sibling.context_length, supports_tools=sibling.supports_tools)
        target = config.MODELS_DIR / (name + ".yaml")
        with target.open("x", encoding="utf-8") as stream:
            yaml.safe_dump(settings, stream, sort_keys=False, allow_unicode=True)
        created.append(target)
        pinned.add(item["gguf_file"].casefold())
        progress(f"  + {name} ({item['gguf_file']})")
    return created, remaining


def add_lmstudio(base_url: str = LMSTUDIO_DEFAULT_URL, progress=print) -> list[Path]:
    key = os.environ.get(LMSTUDIO_KEY_ENV)
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    try:
        resp = httpx.get(f"{base_url.rstrip('/')}/models", headers=headers, timeout=10)
    except httpx.HTTPError as e:
        progress(f"error: cannot reach LM Studio at {base_url} — is the server started? ({e})")
        return []
    if resp.status_code == 401:
        progress(f"error: LM Studio wants an API key — set the {LMSTUDIO_KEY_ENV} env var "
                 "(or disable 'Require API key' in LM Studio's server settings).")
        return []
    if resp.status_code != 200:
        progress(f"error: LM Studio returned HTTP {resp.status_code}: {resp.text[:200]}")
        return []

    from . import gguf
    from .registry import load_models

    models = load_models(config.MODELS_DIR, include_disabled=True)
    local_ids = {m.model for m in models if same_route(m, base_url, local=True)}
    on_machine = _endpoint(base_url) == _endpoint(LMSTUDIO_DEFAULT_URL)
    weights = {p for mid in local_ids if (p := gguf.find_gguf(mid, exact=True))} if on_machine else set()
    created: list[Path] = []
    entries = resp.json().get("data", [])
    if on_machine:
        created, entries = _sync_variants(entries, models, base_url, key, progress)
    for entry in entries:
        model_id = entry.get("id", "")
        if (not isinstance(model_id, str) or not model_id or "embed" in model_id.lower()
                or not _slug(model_id) or _slug(model_id).startswith((".", "_"))):
            continue
        if "\n" in model_id or "\r" in model_id:
            continue
        if model_id in local_ids:
            progress(f"  = {model_id}  (already registered locally)")
            continue
        path_on_disk = gguf.find_gguf(model_id, exact=True) if on_machine else None
        if path_on_disk and path_on_disk in weights:
            progress(f"  = {model_id}  (same local GGUF already registered)")
            continue
        name = registration_name(model_id, models, "local")
        path = config.MODELS_DIR / f"{name}.yaml"
        with path.open("x", encoding="utf-8") as stream:
            stream.write(LMSTUDIO_TEMPLATE.format(
                name=name, base_url=base_url, model_id=model_id,
                key_env=LMSTUDIO_KEY_ENV if key else "null",
                max_tokens=config.LOCAL_MAX_TOKENS))
        local_ids.add(model_id)
        if path_on_disk:
            weights.add(path_on_disk)
        progress(f"  + {name}  ({model_id})")
        created.append(path)
    if not created:
        progress("  nothing new to register.")
    return created


def probe_models(models, probe_local: bool = True) -> dict[str, dict]:
    import shutil
    server_cache: dict[str, list | None] = {}
    states_cache: dict[str, dict | None] = {}

    def server_ids(base_url: str, key_env: str | None):
        if base_url in server_cache:
            return server_cache[base_url]
        key = os.environ.get(key_env) if key_env else None
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        try:
            resp = httpx.get(f"{base_url.rstrip('/')}/models", headers=headers, timeout=2)
            if resp.status_code == 200:
                ids = [e.get("id") for e in resp.json().get("data", [])]
            elif resp.status_code in (401, 403):
                ids = "auth"
            else:
                ids = "offline"
        except (httpx.HTTPError, ValueError):
            ids = "offline"
        server_cache[base_url] = ids
        return ids

    out: dict[str, dict] = {}
    for m in models:
        if not m.enabled:
            out[m.name] = {"status": "disabled", "ok": False,
                           "detail": f"enabled: false in {m.source_file}"}
        elif m.provider == "claude-cli":
            ok = shutil.which("claude") is not None
            out[m.name] = {"status": "ready" if ok else "missing CLI", "ok": ok,
                           "detail": "runs on subscription via claude -p"}
        elif m.provider == "codex-cli":
            from .adapters import _codex_exe
            ok = _codex_exe() is not None
            out[m.name] = {"status": "ready" if ok else "missing CLI", "ok": ok,
                           "detail": "runs on the ChatGPT subscription via "
                                     "codex exec"}
        elif m.provider == "mock":
            out[m.name] = {"status": "ready", "ok": True, "detail": "offline mock"}
        elif getattr(m, "runtime", "default") == "llama.cpp-dory2":
            from .standalone import availability
            out[m.name] = availability(m)
        elif m.local and not probe_local:
            out[m.name] = {"status": "not probed", "ok": False,
                           "detail": "open the Local section to query the server"}
        elif m.local:
            from .lmstudio import lms_exe, model_states
            burl = m.base_url or LMSTUDIO_DEFAULT_URL
            if burl not in states_cache:
                states_cache[burl] = model_states(burl, m.key_env)
            states = states_cache[burl]
            if states is not None:
                preload = "pre-loads via lms before run" if lms_exe() \
                    else "will JIT-load on first request"
                if m.gguf_file:
                    from .quantization import WeightError, pinned_path
                    try:
                        pinned_path(m)
                    except (OSError, WeightError) as exc:
                        out[m.name] = {"status": "missing weights", "ok": False, "detail": str(exc)}
                    else:
                        out[m.name] = {"status": "downloaded", "ok": bool(lms_exe()),
                                       "detail": "Pinned GGUF" if lms_exe() else "LM Studio CLI required"}
                elif m.model not in states:
                    out[m.name] = {"status": "not on server", "ok": False,
                                   "detail": "model not downloaded in LM Studio"}
                elif states[m.model] == "loaded":
                    out[m.name] = {"status": "loaded", "ok": True,
                                   "detail": "model active on server"}
                else:
                    out[m.name] = {"status": "downloaded", "ok": True,
                                   "detail": f"on disk — {preload}"}
                continue
            ids = server_ids(m.base_url or LMSTUDIO_DEFAULT_URL, m.key_env)
            if ids == "offline":
                out[m.name] = {"status": "server offline", "ok": False,
                               "detail": f"no response from {m.base_url}"}
            elif ids == "auth":
                out[m.name] = {"status": "auth failed", "ok": False,
                               "detail": f"server rejected key — check {m.key_env} / .env"}
            elif m.model in ids:
                out[m.name] = {"status": "loaded", "ok": True,
                               "detail": "model active on server"}
            else:
                out[m.name] = {"status": "not loaded", "ok": True,
                               "detail": "server up — will JIT-load on first request"}
        else:
            has_key = bool(m.api_key) or not m.key_env
            out[m.name] = {"status": "key set" if has_key else "no API key",
                           "ok": has_key,
                           "detail": f"env var {m.key_env}" if m.key_env else "no key needed"}
    return out


def resolve_claude_alias(alias: str, timeout_s: int = 90) -> str | None:
    import json as _json
    import shutil as _sh
    import subprocess as _sp

    exe = _sh.which("claude")
    if not exe:
        return None
    from .util import run_capped
    try:
        proc = run_capped(
            [exe, "-p", "--output-format", "json", "--max-turns", "1",
             "--model", alias, "--disallowedTools",
             "Bash,Read,Write,Edit,Glob,Grep,WebFetch,WebSearch,Task"],
            timeout=timeout_s, stdin=_sp.PIPE,
            encoding="utf-8", errors="replace")
        if proc.timed_out:
            return None
        data = _json.loads(proc.stdout or "{}")
    except (_json.JSONDecodeError, OSError, ValueError):
        return None
    from .adapters import _resolve_served_model
    return _resolve_served_model(data.get("modelUsage"), alias)


def claude_registration(alias: str) -> tuple[str, str]:
    alias = _slug(alias.lower())
    concrete = CLAUDE_MODEL_IDS.get(alias) or resolve_claude_alias(alias) or alias
    label = _slug(concrete[len("claude-"):] if concrete.startswith("claude-")
                  else concrete)
    return concrete, f"claude-cli-{label}"


def add_claude(alias: str = "sonnet", progress=print,
               enabled: bool = True) -> Path | None:
    concrete, name = claude_registration(alias)
    if concrete != _slug(alias.lower()):
        progress(f"  '{alias}' resolves to {concrete} — pinning it")

    in_price, out_price = CLAUDE_MODEL_PRICES.get(concrete) or next(
        (v for k, v in CLAUDE_PRICES.items() if k in name), (0.0, 0.0))
    label = name[len("claude-cli-"):]
    path = config.MODELS_DIR / f"{name}.yaml"
    if path.exists():
        progress(f"  = {name}  (already registered, untouched)")
        return None
    path.write_text(CLAUDE_TEMPLATE.format(
        alias=label, model_id=concrete, enabled=str(enabled).lower(),
        in_price=in_price, out_price=out_price,
        max_tokens=config.CLOUD_MAX_TOKENS), encoding="utf-8")
    progress(f"  + {name}  ({concrete})  [pinned]")
    return path
