"""OpenRouter list rates for one eligible endpoint. Billed costs stay in runs/."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import math
import os
import re
import tempfile
from pathlib import Path

import httpx
import yaml

from . import config

CATALOG = "https://openrouter.ai/api/v1/models"
RATES = {"prompt": "input_per_mtok", "completion": "output_per_mtok",
         "input_cache_read": "cache_read_per_mtok", "input_cache_write": "cache_write_per_mtok"}


def _rates(pricing):
    values = {}
    for key, field in RATES.items():
        value = pricing.get(key)
        if value is None:
            continue
        try:
            rate = float(value) * 1_000_000
        except (TypeError, ValueError, OverflowError):
            return {}
        if not math.isfinite(rate) or rate < 0 or isinstance(value, bool):
            return {}
        values[field] = round(rate, 12)
    return values if "input_per_mtok" in values and "output_per_mtok" in values else {}


def endpoint_url(model_id):
    if not re.fullmatch(r"[\w-][\w.-]*/[\w-][\w.:-]*", model_id, re.ASCII):
        raise ValueError("Invalid OpenRouter model ID")
    return f"{CATALOG}/{model_id}/endpoints"


def endpoints(model_id, data):
    if not isinstance(data, dict) or not re.fullmatch(
            re.escape(model_id) + r"(?:-\d{4,8})?", str(data.get("id", ""))):
        return []
    return [e for e in data.get("endpoints") or [] if isinstance(e, dict)]


def fits(endpoint, budget):
    try:
        return (endpoint.get("status") == 0
                and endpoint.get("service_tier") in (None, "", "standard")
                and int(endpoint.get("max_completion_tokens") or 0) >= budget
                and int(endpoint.get("context_length") or 0) > budget
                and isinstance(endpoint.get("supported_parameters"), list)
                and "max_tokens" in endpoint["supported_parameters"])
    except (TypeError, ValueError, OverflowError):
        return False


def quote(model, routes):
    """Keep a recorded reference host. Never substitute a different rate silently."""
    required = {"max_tokens"}
    for category in ("", *config.CATEGORY_SAMPLING_PROFILE):
        required.update(model.sampling_payload(category))
    if model.supports_tools:
        required.add("tools")
    choices = []
    for endpoint in routes:
        if not fits(endpoint, model.max_tokens):
            continue
        if not all(key in endpoint["supported_parameters"] for key in required):
            continue
        tag = endpoint.get("tag")
        if not isinstance(tag, str) or not re.fullmatch(r"[\w./:-]+", tag, re.ASCII):
            continue
        if model.pricing_endpoint and tag != model.pricing_endpoint:
            continue
        raw = endpoint.get("pricing")
        rates = _rates(raw) if isinstance(raw, dict) else {}
        if not rates:
            continue
        overrides = raw.get("overrides") or []
        if overrides:
            if len(overrides) != 1 or not isinstance(overrides[0], dict):
                continue
            tier = overrides[0]
            threshold = tier.get("min_prompt_tokens")
            long_rates = _rates(tier)
            if type(threshold) is not int or threshold <= 0 or not long_rates:
                continue
            rates["long_min_tokens"] = threshold
            rates.update({"long_" + k: v for k, v in long_rates.items()})
        choices.append((tag, rates))
    if not choices:
        return None
    choices.sort(key=lambda pair: (pair[1]["input_per_mtok"] + pair[1]["output_per_mtok"], pair[0]))
    return choices[(len(choices) - 1) // 2]


def merged_rates(model, rates):
    previous = {k: v for k, v in model.pricing.items() if not k.startswith("long_")}
    return {**previous, **rates}


def _write(path, original, updates):
    if path.is_symlink() or path.read_bytes() != original:
        raise ValueError(f"{path.name} changed during refresh")
    data = yaml.safe_load(original)
    text = original.decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    for key, value in updates.items():
        field = yaml.safe_dump(value, default_flow_style=True, sort_keys=False,
                               width=10000).split("\n...")[0].strip()
        line = f"{key}: {field}"
        if key in data:
            text = re.sub(rf"^{key}:[^\r\n]*", lambda _: line, text, count=1, flags=re.M)
        else:
            text = text.rstrip("\r\n") + newline + line + newline
    if yaml.safe_load(text) != {**data, **updates}:
        raise ValueError(f"Cannot safely update {path.name}")
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        temp = Path(folder) / path.name
        temp.write_bytes(text.encode("utf-8"))
        os.replace(temp, path)


def refresh(apply: bool = False, progress=print) -> dict:
    from .registry import Model, _model_fields, load_models

    models = [m for m in load_models(config.MODELS_DIR) if not m.local
              and (m.base_url or "").rstrip("/") == "https://openrouter.ai/api/v1"]
    changed, missing = [], []
    asof = date.today().isoformat()
    with httpx.Client(timeout=10, headers={"Cache-Control": "no-cache"}) as client:
        def check(model):
            path = config.MODELS_DIR / model.source_file
            original = path.read_bytes()
            if path.is_symlink() or Model(**_model_fields(path), source_file=path.name) != model:
                return original, None
            try:
                response = client.get(endpoint_url(model.model))
                response.raise_for_status()
                data = response.json().get("data")
                return original, quote(model, endpoints(model.model, data))
            except (httpx.HTTPError, ValueError, TypeError, AttributeError):
                return original, None

        with ThreadPoolExecutor(max_workers=4) as pool:
            for model, (original, result) in zip(models, pool.map(check, models)):
                if not result:
                    missing.append(model.name)
                    progress(f"  {model.name}: no verified matching endpoint")
                    continue
                tag, rates = result
                updated = merged_rates(model, rates)
                if (updated == model.pricing and model.pricing_set and
                        (tag == model.pricing_endpoint or not any(rates.values()))):
                    continue
                keys = ("input_per_mtok", "output_per_mtok", "cache_read_per_mtok", "cache_write_per_mtok")
                if any("long_min_tokens" in r for r in (model.pricing, updated)):
                    keys += ("long_min_tokens",) + tuple("long_" + k for k in keys)
                old = tuple(model.pricing.get(k) for k in keys)
                new = tuple(updated.get(k) for k in keys)
                free = model.pricing_set and old[:2] == (0, 0) and any(new[:2])
                changed.append(dict(model=model.name, id=model.model, endpoint=tag,
                                    old=old, new=new, was_free=free))
                progress(f"  {model.name} ({tag}) {old} -> {new}")
                if apply:
                    _write(config.MODELS_DIR / model.source_file, original, {
                        "pricing": updated, "pricing_endpoint": tag, "pricing_asof": asof})
    checked = len(models) - len(missing)
    progress(f"{len(changed)} changed, {checked - len(changed)} unchanged, "
             f"{len(missing)} unverified" + (" (written)" if apply else " (dry run)"))
    return dict(checked=checked, changed=changed, missing=missing, asof=asof, applied=apply)
