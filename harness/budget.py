import os

from . import config

BALANCE_TIMEOUT_S = 15


def _openrouter_balance(key: str) -> dict | None:
    import httpx
    h = {"Authorization": f"Bearer {key}"}
    out: dict = {"provider": "openrouter"}
    try:
        r = httpx.get("https://openrouter.ai/api/v1/credits", headers=h,
                      timeout=BALANCE_TIMEOUT_S)
        if r.status_code != 200:
            return {"provider": "openrouter", "error":
                    f"HTTP {r.status_code}: {r.text[:120]}"}
        d = (r.json() or {}).get("data") or {}
        granted = float(d.get("total_credits") or 0)
        used = float(d.get("total_usage") or 0)
        out["remaining"] = round(granted - used, 4)
        out["account_balance"] = out["remaining"]
        out["key_allowance"] = "Key allowance unavailable"
        out["detail"] = f"${granted:,.2f} granted, ${used:,.2f} used"
    except (httpx.HTTPError, ValueError) as e:
        return {"provider": "openrouter", "error": f"{type(e).__name__}: {e}"}
    try:
        r = httpx.get("https://openrouter.ai/api/v1/auth/key", headers=h,
                      timeout=BALANCE_TIMEOUT_S)
        if r.status_code == 200:
            d = (r.json() or {}).get("data") or {}
            lim = d.get("limit_remaining")
            if lim is not None:
                lim = float(lim)
                period = d.get("limit_reset")
                label = f"{period.capitalize()} key" if period in ("daily", "weekly", "monthly") else "Key"
                out["key_allowance"] = f"{label} allowance ${lim:,.2f}"
                if out.get("remaining") is None or lim < out["remaining"]:
                    out["remaining"] = round(lim, 4)
                    out["binding"] = "key limit"
                if isinstance(d.get("limit"), (int, float)):
                    out["key_allowance"] += f" of ${d['limit']:,.2f}"
                out["key_allowance"] += " remaining"
            elif "limit" in d and d["limit"] is None:
                out["key_allowance"] = "No key limit"
    except (httpx.HTTPError, TypeError, ValueError):
        pass
    out["balance_summary"] = f"Account ${out['account_balance']:,.2f} · {out['key_allowance']}"
    return out


def _moonshot_balance(key: str) -> dict | None:
    import httpx
    h = {"Authorization": f"Bearer {key}"}
    try:
        r = httpx.get("https://api.moonshot.ai/v1/users/me/balance", headers=h,
                      timeout=BALANCE_TIMEOUT_S)
        if r.status_code != 200:
            return {"provider": "moonshot", "error":
                    f"HTTP {r.status_code}: {r.text[:120]}"}
        d = (r.json() or {}).get("data") or {}
        avail = float(d.get("available_balance") or 0)
        cash = float(d.get("cash_balance") or 0)
        voucher = float(d.get("voucher_balance") or 0)
        return {"provider": "moonshot", "remaining": round(avail, 4),
                "detail": f"${cash:,.2f} cash + ${voucher:,.2f} voucher"}
    except (httpx.HTTPError, ValueError) as e:
        return {"provider": "moonshot", "error": f"{type(e).__name__}: {e}"}


BALANCE_LOOKUP = {"openrouter.ai": _openrouter_balance,
                  "api.moonshot.ai": _moonshot_balance}

NO_BALANCE_API = {
    "anthropic": "Remaining credits unavailable with this key. See Claude Console billing.",
    "claude-cli": "a subscription has no balance to read",
    "codex-cli": "a subscription has no balance to read",
}


def balance_for(model) -> dict | None:
    if model.local:
        return None
    why = NO_BALANCE_API.get(model.provider)
    if why:
        return {"provider": model.provider, "unavailable": why}
    base = model.base_url or ""
    if base.rstrip("/") == "https://api.openai.com/v1":
        return {"provider": "OpenAI", "unavailable": "Remaining credits unavailable with this key. See organization billing."}
    for host, fn in BALANCE_LOOKUP.items():
        if host in base:
            key = os.environ.get(model.key_env or "") or ""
            if not key:
                return {"provider": host, "error": f"{model.key_env} not set"}
            return fn(key)
    return {"provider": base or model.provider,
            "unavailable": "no balance endpoint known for this host"}


def _pool_key(m) -> str:
    base = (m.base_url or m.provider or "").lower().rstrip("/")
    return base.removeprefix("https://").removeprefix("http://")


def balances(models) -> dict:
    """One dict per provider pool (keyed by normalized base_url so spelling
    variants share it), aliased under every model name. Each dict carries
    its "pool" key — callers group by that, never by object identity."""
    out: dict = {}
    seen: dict = {}
    for m in models:
        base = _pool_key(m)
        if base in seen:
            out[m.name] = seen[base]
            continue
        b = balance_for(m)
        if b is not None:
            b["pool"] = base
        seen[base] = b
        out[m.name] = b
    return out


def _providers() -> dict:
    from .registry import load_models
    return {m.name: m.provider for m in load_models(include_disabled=True)}


def _api_samples(info, task, model, registry, sampling):
    """Group comparable trials by model so repeated runs get one vote."""
    samples = {}
    for row in info.get("history", ()):
        name = row["model"]
        peer = registry.get(name)
        meta = row.get("model_meta") or {}
        if not peer or peer.local or peer.is_cli or meta.get("local"):
            continue
        revision = getattr(task, "content_hash", None)
        if revision and row.get("task_hash") != revision:
            continue
        settings = sampling.get(row["run_id"], {}).get(name, {})
        if settings.get("max_tokens") != model.max_tokens:
            continue
        attempts = row.get("attempts") or [row]
        if any(a.get("tokens_in") is None or a.get("tokens_out") is None for a in attempts):
            continue
        if not any(a["tokens_in"] or a["tokens_out"] for a in attempts):
            continue
        samples.setdefault(name, []).append(row)
    return samples


def _peers(samples, model, registry):
    peers = {k: v for k, v in samples.items() if k != model.name}
    route = {k: v for k, v in peers.items() if registry[k].provider == model.provider
             and _pool_key(registry[k]) == _pool_key(model)}
    peers = route or peers
    family = {k: v for k, v in peers.items()
              if model.family and registry[k].family == model.family}
    return family if len(family) >= 2 or (family and not route) else peers


def _output_scales(samples, model, registry, tasks):
    """Learn verbosity only from overlapping tasks in the same category."""
    from statistics import fmean, median

    def output(rows):
        return fmean(sum(a["tokens_out"] for a in r.get("attempts") or [r]) for r in rows)

    ratios = {}
    for tid, group in samples.items():
        if model.name not in group:
            continue
        peers = _peers(group, model, registry)
        category = getattr(tasks[tid], "category", None)
        if peers and category and (baseline := fmean(map(output, peers.values()))):
            ratios.setdefault(category, []).append(output(group[model.name]) / baseline)
    return {k: min(3, max(.5, 1 + (median(v) - 1) * len(v) / (len(v) + 2)))
            for k, v in ratios.items() if len(v) >= 2}


def _quote(model, row, scale, *, default_route=None):
    if (row["model"] == model.name and row.get("cost_source") == "billed"
            and row.get("cost_usd") is not None
            and row.get("route_model", default_route or model.model) == model.model):
        return row["cost_usd"]
    total = 0.0
    for a in row.get("attempts") or [row]:
        output = a["tokens_out"]
        if scale != 1:
            output = min(model.max_tokens, round(output * scale))
        cost = model.cost_usd(a["tokens_in"], output, a.get("cache_read_tokens"),
                              a.get("cache_write_tokens"))
        if cost is None:
            return None
        total += cost
    return total


def _api_forecast(model, tasks, td, registry, sampling, calibration):
    from statistics import fmean, median

    samples = {tid: _api_samples(td.get(tid, {}), task, model, registry, sampling)
               for tid, task in calibration.items()}
    scales = _output_scales(samples, model, registry, calibration)
    cells = {}
    risk = None
    high = 0.0
    for tid in tasks:
        route = model.for_task(tid) if getattr(model, "paid_task", None) else model
        group = samples[tid]
        task = tasks[tid]
        own = group.get(model.name)
        sources = {model.name: own} if own else _peers(group, model, registry)
        scale = 1 if own else scales.get(getattr(task, "category", None), 1)
        previous = getattr(model, "legacy_route", "") or model.model
        quotes = [[_quote(route, row, scale, default_route=previous) for row in rows]
                  for rows in sources.values()]
        if not quotes or any(None in values for values in quotes):
            info = td.get(tid, {})
            saved = info.get("agg", {}).get(model.name, {}).get("cost_usd")
            if "history" not in info and saved is not None and route.model == previous:
                high += saved
                cells[tid] = {"cost": saved, "basis": "known"}
            else:
                cells[tid] = {"cost": None, "basis": "blind"}
            continue
        fallback = any(_pool_key(registry[k]) != _pool_key(model)
                       or registry[k].provider != model.provider for k in sources)
        cost = (median if fallback else fmean)(map(fmean, quotes))
        high += max(map(fmean, quotes))
        matched = own and all(r.get("route_model", previous) == route.model for r in own)
        cells[tid] = {"cost": round(cost, 6), "basis": "known" if matched else "projected",
                      "fallback": fallback,
                      "sources": len(sources), "output_scale": round(scale, 3)}
        if getattr(task, "max_retries", 0) > 0:
            prompt = round(fmean(fmean((r.get("attempts") or [r])[0]["tokens_in"]
                                       for r in rows) for rows in sources.values()))
            price = route.cost_usd(prompt, route.max_tokens)
            if price is not None and 2 * price - cost > (risk or {}).get("extra", 0):
                risk = {"task": tid, "cost": round(2 * price, 6),
                        "extra": round(2 * price - cost, 6)}
    return cells, risk, round(high, 6)


def _subscription_forecast(model, task_ids, task_data, providers, repeats):
    """Reprice previous attempts, including cache traffic, at this model's rates."""
    from .apicost import cli_usage_estimate

    subtotal = 0.0
    measured = projected = partial = 0
    for tid in sorted(task_ids):
        cells = (task_data.get(tid) or {}).get("agg", {})
        own = cells.get(model.name)
        result = cli_usage_estimate([own], model) if own else None
        if result:
            subtotal += result["usd"]
            measured += 1
            partial += bool(result["missing"])
            continue
        peers = [quote["usd"] for name, cell in cells.items()
                 if name != model.name and providers.get(name) == model.provider
                 and (quote := cli_usage_estimate([cell], model)) and not quote["missing"]]
        if peers:
            subtotal += sum(peers) / len(peers)
            projected += 1
    missing = len(task_ids) - measured - projected
    return {"model": model.name, "tasks": len(task_ids), "measured": measured,
            "projected": projected, "missing": missing, "partial": partial,
            "per_run": subtotal if measured + projected else None,
            "total": subtotal * repeats if measured + projected else None}


def estimate(models, tasks, repeat: int = 1, *, mirror_ids=()) -> dict:
    from . import report
    from .registry import load_models
    from .tasks import tasks_for
    runs = report.load_all_runs()
    td = report.collect_task_data(runs)
    sampling = {r["run_id"]: (r.get("manifest") or {}).get("model_sampling") or {}
                for r in runs}
    selected = {m.name: {t.id: t for t in tasks_for(m, tasks)} for m in models}
    reps = max(1, repeat)
    registry, calibration = {}, {}
    if any(not m.local and not m.is_cli for m in models):
        from .tasks import load_tasks
        registry = {m.name: m for m in load_models(include_disabled=True)}
        registry.update({m.name: m for m in models})
        calibration = {t.id: t for t in load_tasks() if t.id in td}
    calibration.update({t.id: t for t in tasks})
    by_provider = _providers() if any(m.is_cli for m in models) else {}
    rows = []
    unknown = []
    cli_rows = []
    cells = unpriced = 0
    for m in models:
        want = selected[m.name]
        mirrored = set(want).intersection(mirror_ids)
        cells += len(want) + len(mirrored)
        if m.is_cli:
            cli = _subscription_forecast(m, want, td, by_provider, reps)
            if mirrored:
                other = _subscription_forecast(m, mirrored, td, by_provider, reps)
                if other["total"] is not None:
                    cli["total"] += other["total"]
            cli_rows.append(cli)
        billed = not m.local and not m.is_cli
        risk = None
        high = None
        if billed:
            per_task, risk, high = _api_forecast(m, want, td, registry, sampling, calibration)
        else:
            per_task = {tid: {"cost": 0.0, "basis": "free"} for tid in want}
        measured = [v["cost"] for v in per_task.values() if v["basis"] == "known"]
        estimates = [v["cost"] for v in per_task.values() if v["basis"] == "projected"]
        known, projected = sum(measured), sum(estimates)
        mirror_known = sum(per_task[t]["cost"] for t in mirrored if per_task[t]["basis"] == "known")
        mirror_projected = sum(per_task[t]["cost"] for t in mirrored if per_task[t]["basis"] == "projected")
        priced, modelled = len(measured), len(estimates)
        blind = sum(v["basis"] == "blind" for v in per_task.values())
        missing = len(want) - priced
        basis = ("own" if priced and not modelled else
                 "mixed" if priced else
                 "peer" if modelled else "none")
        if billed and blind:
            unknown.append(m.name)
            unpriced += blind + sum(per_task[t]["basis"] == "blind" for t in mirrored)
        rows.append({"model": m.name, "priced": priced, "tasks": len(want),
                     **({"paid_route": f"All tasks paid via {m.pricing_endpoint}"}
                        if getattr(m, "legacy_route", "") else {}),
                     **({"paid_route": m.paid_task_note} if getattr(m, "paid_task", None)
                        and m.paid_task["id"] in want else {}),
                     "missing": missing, "modelled": modelled, "blind": blind,
                     "basis": basis, "retry_scenario": risk, "high_peer": high,
                     "fallback": sum(bool(v.get("fallback")) for v in per_task.values()),
                     "known": round((known + mirror_known) * reps, 6),
                     "projected": round((projected + mirror_projected) * reps, 6),
                     "per_sweep": round(known + projected, 6),
                     "total": round((known + projected + mirror_known + mirror_projected) * reps, 6),
                     "local": bool(m.local),
                     "subscription": m.is_cli,
                     "per_task": per_task})
    billed_rows = [r for r in rows
                   if not r["local"] and not r["subscription"]]
    return {"rows": rows,
            "cli_rows": cli_rows,
            "billable": round(sum(r["total"] for r in billed_rows), 4),
            "known": round(sum(r["known"] for r in billed_rows), 4),
            "projected": round(sum(r["projected"] for r in billed_rows), 4),
            "cells": cells * reps,
            "unpriced_cells": unpriced * reps,
            "unknown_models": unknown, "repeat": reps}


def max_spend_usd() -> float | None:
    raw = os.environ.get("MAX_SPEND_USD")
    if raw is None:
        raw = config.load_settings().get("max_spend_usd")
    try:
        v = float(raw)
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None


class SpendExceeded(Exception):
    pass


class SpendTracker:
    """Shared across model threads in parallel mode: every mutation is
    locked, and once the ceiling is crossed EVERY subsequent add() raises —
    a one-shot flag would disarm the guard for the other threads."""

    def __init__(self, cap: float | None = None):
        import threading
        self.cap = cap if cap is not None else max_spend_usd()
        self.spent = 0.0
        self.tripped = False
        self._lock = threading.Lock()

    def add(self, cost) -> None:
        if not cost or self.cap is None:
            return
        with self._lock:
            self.spent += float(cost)
            over = self.spent > self.cap
            if over:
                self.tripped = True
        if over:
            raise SpendExceeded(
                f"run stopped: ${self.spent:,.2f} spent, over the "
                f"${self.cap:,.2f} ceiling. Nothing already recorded is lost. "
                f"Raise max_spend_usd in settings.local.json (or set "
                f"MAX_SPEND_USD) to continue.")

    def remaining(self) -> float | None:
        return None if self.cap is None else round(self.cap - self.spent, 4)


def preflight(models, tasks, repeat: int = 1, *, mirror_ids=()) -> dict:
    est = estimate(models, tasks, repeat, mirror_ids=mirror_ids) if mirror_ids else estimate(models, tasks, repeat)
    bal = balances(models)
    cap = max_spend_usd()
    problems = []
    pooled: dict = {}
    for m in models:
        b = bal.get(m.name) or {}
        rem = b.get("remaining")
        if rem is None:
            continue
        mine = next((r["total"] for r in est["rows"] if r["model"] == m.name), 0)
        entry = pooled.setdefault(b.get("pool") or b.get("provider"),
                                  {"b": b, "total": 0.0, "models": []})
        entry["total"] += mine
        if mine:
            entry["models"].append(m.name)
    for entry in pooled.values():
        b, total = entry["b"], entry["total"]
        if total and b["remaining"] < total:
            who = (entry["models"][0] if len(entry["models"]) == 1 else
                   f"{len(entry['models'])} models ({', '.join(entry['models'])})")
            problems.append(
                f"{who}: needs about ${total:,.2f} but {b['provider']} "
                f"reports ${b['remaining']:,.2f} available"
                + (f" ({b['binding']})" if b.get("binding") else ""))
    if cap is not None and est["billable"] > cap:
        problems.append(f"estimated ${est['billable']:,.2f} exceeds the "
                        f"${cap:,.2f} ceiling")
    return {"estimate": est, "balances": bal, "cap": cap, "problems": problems}
