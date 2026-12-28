"""Read-only summaries for model reports and comparison views."""
from collections import Counter, defaultdict
import json
import math
from pathlib import Path, PurePosixPath
import re
from statistics import fmean
from urllib.parse import quote

from . import config


_EFFORT_LEVELS = {
    "claude-opus-5-6": "medium", "claude-opus-5-5": "medium",
    "claude-sonnet-5-6": "medium", "claude-sonnet-5-5": "high",
    "claude-haiku-5-5": "medium", "claude-opus-5": "high", "claude-sonnet-5": "high",
    "claude-fable-5-2": "high", "claude-fable-5-1": "high", "claude-fable-5": "high",
    "claude-opus-4-8": "high", "claude-opus-4-7": "high", "claude-opus-4-6": "high",
    "claude-sonnet-4-6": "high",
}
_EFFORT_DOCS = {
    ("anthropic", "https://api.anthropic.com"): (
        "Claude Messages API", "https://platform.claude.com/docs/en/build-with-claude/effort",
        _EFFORT_LEVELS),
    ("claude-cli", ""): (
        "Claude Code", "https://code.claude.com/docs/en/model-config#adjust-effort-level",
        {**_EFFORT_LEVELS, "claude-fable-5-2": "medium", "claude-sonnet-5-5": "medium",
         "claude-opus-4-7": "xhigh"}),
    ("openai", "https://api.moonshot.ai/v1"): (
        "Moonshot API", "https://platform.kimi.ai/docs/guide/use-reasoning-effort",
        {"kimi-k3.1-pro": "max", "kimi-k3.2-flash": "max"}),
    ("openai", "https://api.openai.com/v1"): (
        "OpenAI API", "https://developers.openai.com/api/docs/guides/reasoning",
        {"gpt-6.3-astra": "medium"}),
}
_EFFORT_CHECKED = "2026-12-25"


def effort_policy(model):
    """Display metadata only. Never set a request parameter from this table."""
    if not model or getattr(model, "local", False):
        return None
    provider = getattr(model, "provider", "")
    route = (getattr(model, "base_url", "") or "").rstrip("/")
    transport, source, levels = _EFFORT_DOCS.get((provider, route), ("", "", {}))
    default = levels.get(getattr(model, "model", ""))
    checked = _EFFORT_CHECKED
    if default and model.model == "kimi-k3.2-flash":
        source = "https://platform.kimi.ai/docs/guide/kimi-k3-2-flash-quickstart"
        checked = "2026-12-26"
    cli = provider in ("claude-cli", "codex-cli")
    extra = getattr(model, "extra", None) or {}
    if cli:
        chosen = getattr(model, "effort", None)
    elif provider == "anthropic":
        output = extra.get("output_config")
        chosen = output.get("effort") if isinstance(output, dict) else None
    else:
        reasoning = extra.get("reasoning")
        chosen = extra.get("reasoning_effort") or (
            reasoning.get("effort") if isinstance(reasoning, dict) else None)
    if not chosen and not default and not cli:
        return None
    label = (f"Explicit · {chosen}" if chosen else
             f"Inherited · documented default {default}" if default else
             "Inherited · level unknown")
    return dict(label=label, requested=chosen or "inherited", default=default,
                transport=transport if default else "", source=source if default else "",
                checked=checked if default else "", cli=cli)


def effort_record(model):
    policy = effort_policy(model)
    if policy is None:
        return {}
    record = {"effort_request": policy["requested"]}
    if policy["default"] and policy["requested"] == "inherited":
        record.update(effort_default=policy["default"], effort_default_asof=policy["checked"],
                      effort_default_source=policy["source"])
    return record


def recorded_effort(row):
    value = row.get("effort_used") or row.get("effort_request")
    if not value:
        return "Unrecorded"
    if value != "inherited":
        return f"Explicit · {value}"
    default = row.get("effort_default")
    if default:
        return f"Inherited · documented default {default}"
    return "Inherited · level unknown"


def effort_summary(rows):
    counts = Counter(recorded_effort(r) for r in rows)
    if not counts:
        return "Unrecorded"
    if len(counts) == 1:
        return next(iter(counts))
    return "Mixed · " + ", ".join(f"{key} ({n})" for key, n in sorted(counts.items()))


def completion(rows):
    """A checked workspace counts as delivered even at the agent turn limit."""
    tasks = defaultdict(list)
    errors = Counter()
    unknown = unscored = 0
    for row in rows:
        score = row.get("score") or {}
        if score.get("status") != "scored" or score.get("score") is None:
            unscored += 1
            continue
        status = row.get("status")
        if status not in ("ok", "max_turns", "error"):
            unknown += 1
            continue
        if status == "error":
            final = (row.get("attempts") or [{}])[-1]
            errors[final.get("error_kind") or row.get("failure_mode") or "other"] += 1
            continue
        tasks[row["task"]].append(score["score"])
    done = sum(map(len, tasks.values()))
    total = done + sum(errors.values())
    return dict(done=done, total=total, unknown=unknown, unscored=unscored,
                rate=done / total if total else None, tasks=len(tasks),
                score=fmean(fmean(v) for v in tasks.values()) if tasks else None,
                errors=errors.most_common(), runaway=errors["runaway"])


def by_model(task_data):
    rows = defaultdict(list)
    for info in task_data.values():
        for row in info["history"]:
            rows[row["model"]].append(row)
    return {name: completion(history) for name, history in rows.items()}


def video(model):
    key = getattr(model, "youtube_id", "")
    if isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_-]{11}", key):
        return "https://www.youtube.com/watch?v=" + key
    return ""


_SOURCES = json.loads((Path(__file__).with_name("presentation") / "gguf_sources.json").read_text(encoding="utf8"))


def source_revision(file, size):
    source = _SOURCES.get(file, {})
    return source.get("revision") if source.get("bytes") == size else None


def gguf_link(file, size=None):
    parts = file.split("/") if isinstance(file, str) else []
    if (len(parts) < 3 or not file.lower().endswith(".gguf")
            or any(not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._ +()-]*", x) for x in parts)):
        return ""
    owner, repo, *path = [quote(p, safe="") for p in parts]
    rev = source_revision(file, size) or "main"
    return f"https://huggingface.co/{owner}/{repo}/blob/{rev}/" + "/".join(path)


_FLAGS = {"temperature": "temp", "top_k": "top-k", "top_p": "top-p", "min_p": "min-p",
          "seed": "seed", "presence_penalty": "presence-penalty",
          "frequency_penalty": "frequency-penalty", "repetition_penalty": "repeat-penalty"}


def _settings(values):
    allowed = {"temperature", "top_a", *_FLAGS}
    if not isinstance(values, dict):
        return None
    return {k: v for k, v in values.items()
            if k in allowed and type(v) in (int, float) and math.isfinite(v)}


def _load_data(history, manifests):
    groups = {}
    for row in history:
        actual = (row.get("hardware") or {}).get("actual") or {}
        ctx = actual.get("context_length") or (row.get("context") or {}).get("loaded")
        if type(ctx) is not int or ctx <= 0:
            continue
        slots = actual.get("parallel")
        gpu = (manifests.get(row["run_id"], {}).get("env") or {}).get("gpu")
        placement = actual.get("placement", "unknown")
        groups[(ctx, gpu, slots, placement)] = dict(ctx=ctx, gpu=gpu, slots=slots, placement=placement,
                                                    run=row["run_id"], observed=bool(actual.get("context_length")))
    return sorted(groups.values(), key=lambda r: r["ctx"])


def setup(model, history, manifests, local):
    if not local:
        return None
    verified = {(w.get("gguf_file"), w.get("gguf_bytes"), w.get("quantization"))
                for row in history if (w := row.get("weights") or {}).get("verified")}
    registered = (getattr(model, "gguf_file", ""), getattr(model, "gguf_bytes", 0),
                  getattr(model, "quantization", ""))
    file, size, quant = next(iter(verified)) if len(verified) == 1 else registered
    link = gguf_link(file, size)
    loads = _load_data(history, manifests)
    from .quantization import recorded
    observed_quants = {recorded(r) for r in history} - {""}
    usable = bool(link and len(verified) <= 1 and registered == (file, size, quant)
                  and not observed_quants - {quant})
    if not link:
        file, size, quant = "", None, None
    if not usable and len(verified) != 1:
        link = ""
    if len(verified) > 1 or (not verified and observed_quants - {quant}):
        file, size, quant = "", None, None
    commands = []
    dory = getattr(model, "runtime", "") == "llama.cpp-dory2"
    if usable and model and model.local and type(size) is int and size > 0:
        for profile, category in (("Coding", "coding-python"), ("Reasoning", "reasoning"),
                                  ("General", "long-context")):
            configured = model.sampling_payload(category)
            settings = _settings(configured)
            if settings is None or len(settings) != len(configured):
                continue
            samples = [row.get("sampling_used") for row in history
                       if config.sampling_profile_for(row["category"]) == profile.lower()]
            count = sum(x == settings for x in samples)
            caption = (f"{count}/{len(samples)} trials match these sampling settings"
                       if samples else "No trials for this profile")
            flags = " ".join(f"--{_FLAGS[k]} {v}" for k, v in settings.items() if k in _FLAGS)
            name = PurePosixPath(file).name
            ctx = min(32768, model.context_length or 32768)
            if dory:
                ctx = 65536
            cmd = f'llama-server --model "./{name}" --parallel 1 --ctx-size {ctx}'
            if dory:
                cmd += (' --jinja --reasoning on --flash-attn on --no-context-shift'
                        ' --override-kv "dory2.num_loops=int:2,dory2.recurrent_kv_cache_mode=str:per_loop"')
            if flags:
                cmd += " " + flags
            from .adapters import _lmstudio_param_names
            api = dict(settings, model=model.model, max_tokens=model.max_tokens)
            _lmstudio_param_names(api, model)
            commands.append(dict(profile=profile, caption=caption, sampling=json.dumps(settings, indent=2),
                                 api=json.dumps(api, indent=2), ctx=ctx,
                                 command=cmd if settings.keys() <= _FLAGS.keys() else ""))
    observed = Counter()
    for row in history:
        settings = _settings(row.get("sampling_used"))
        if settings is None or settings != row.get("sampling_used"):
            continue
        profile = config.sampling_profile_for(row["category"]) or "other"
        budget = ((manifests.get(row["run_id"], {}).get("model_sampling") or {})
                  .get(row["model"], {}).get("max_tokens"))
        observed[profile, json.dumps(settings, sort_keys=True, indent=2), budget] += 1
    records = [dict(profile=category.capitalize(), sampling=payload, budget=budget, count=n)
               for (category, payload, budget), n in observed.most_common()]
    return dict(file=file, size=size, quant=quant, link=link, revision=source_revision(file, size),
                records=records, dory=dory,
                verified=len(verified) == 1, conflict=bool((registered[0] or verified) and not usable),
                identifier=model.model if usable else "", loads=loads, commands=commands,
                max_tokens=getattr(model, "max_tokens", None) if usable else None)


def highlights(cats, graded, total):
    from .report import _fmt_score as _score_text
    ranked = sorted((c for c in cats if c["score"] is not None),
                    key=lambda c: (-c["score"], -c["count"], c["name"]))
    if not ranked:
        return "No scored tasks yet", []
    best, weak = ranked[0], ranked[-1]
    weak = next(c for c in ranked if c["score"] == weak["score"])
    if len(ranked) == 1:
        return f"{len(graded)} of {total} tasks scored · one category measured", []
    if len(graded) < total:
        title = f"Partial results · {len(graded)} of {total} tasks scored"
    elif best["score"] == weak["score"]:
        title = "Full credit across every category" if best["score"] == 1 else "Even scores across categories"
    else:
        title = f"{best['label']} {_score_text(best['score'])} · {weak['label']} {_score_text(weak['score'])}"
    facts = []
    if best["score"] != weak["score"]:
        for label, c in (("Highest mean", best), ("Lowest mean", weak)):
            tied = [item for item in ranked if item["score"] == c["score"]]
            facts.append(dict(label=label, category=c["label"], value=c["score"],
                              tied=len(tied)-1, count=c["count"], task=c["example"]))
    return title, facts


def _sum_known(values):
    values = list(values)
    return sum(values) if all(v is not None for v in values) else None


def _ratio(total, count):
    return total / count if total is not None and count else None


def _resources(rows, basis):
    from . import report

    def cost(row):
        if basis == "GPU electricity":
            return report._energy_usd(row.get("_energy_wh")) or None
        if basis == "CLI API estimate":
            quote = report._cli_estimate([row])
            return quote["usd"] if quote and not quote["missing"] else None
        return row.get("cost_usd")

    return dict(cost=_sum_known(cost(r) for r in rows),
                ms=_sum_known(r.get("wall_ms") for r in rows),
                tokens=_sum_known(r.get(k) for r in rows for k in ("tokens_in", "tokens_out")))


def _output_usage(rows, manifests):
    from .report import PASS_LINE
    buckets = [0] * 6
    missing = near_pass = reasoning = exhausted_fail = 0
    for row in rows:
        manifest = manifests.get(row["run_id"]) or {}
        default_cap = ((manifest.get("model_sampling") or {}).get(row["model"]) or {}).get("max_tokens")
        attempts = row.get("attempts") or []
        if not attempts:
            if row.get("n_attempts") != 1:
                missing += row.get("n_attempts") or 1
                continue
            attempts = [row]
        for attempt in attempts:
            cap = attempt.get("max_tokens_used") or default_cap
            out = attempt.get("over_cap_tokens") or attempt.get("tokens_out")
            if not cap or cap <= 0 or out is None or out < 0:
                missing += 1
                continue
            idx = sum(out >= cap * threshold for threshold in (.25, .5, .75, .9, 1))
            buckets[idx] += 1
            last = attempt is attempts[-1]
            if last and idx == 4 and row["score"]["score"] >= PASS_LINE:
                near_pass += 1
            if idx == 5 and (attempt.get("error") or (last and row["score"]["score"] < PASS_LINE)):
                exhausted_fail += 1
                if attempt.get("reasoning_tokens") == out:
                    reasoning += 1
    labels = ("Below 25%", "25–<50%", "50–<75%", "75–<90%", "90–<100%", "100% or more")
    return dict(bands=list(zip(labels, buckets)), known=sum(buckets), missing=missing,
                near_pass=near_pass, exhausted=buckets[-1], exhausted_fail=exhausted_fail,
                reasoning=reasoning)


def efficiency(history, manifests, tiers, tdefs, summary):
    """Resource totals count trials. Score groups give each measured task one vote."""
    from . import report
    rows = [r for r in history if (r.get("score") or {}).get("status") == "scored"
            and r["score"].get("score") is not None]
    if not rows:
        return None
    failed = [r for r in rows if r["score"]["score"] < report.PASS_LINE]
    passed = len(rows) - len(failed)
    if summary.get("local"):
        basis = "GPU electricity"
    elif report._is_subscription(rows):
        basis = "CLI API estimate"
    else:
        receipts = all(r.get("cost_source") == "billed" and r.get("cost_usd") is not None
                       and all(a.get("cost_usd") is not None for a in r.get("attempts") or [])
                       for r in rows)
        basis = ("API receipts" if receipts
                 else "API list price" if all(r.get("cost_source") == "list" for r in rows)
                 else "API recorded cost")
    total = _resources(rows, basis)
    lost = _resources(failed, basis)
    losses = defaultdict(list)
    for r in failed:
        losses[r["task"]].append(r)
    breakdown = [dict(task=tid, count=len(group), **_resources(group, basis))
                 for tid, group in losses.items()]
    breakdown.sort(key=lambda r: (-(r["cost"] or 0), -(r["ms"] or 0), r["task"]))
    per = {k: _ratio(v, passed) for k, v in total.items()}
    share = _ratio(lost["cost"], total["cost"])
    usage = _output_usage(rows, manifests)
    agents = [r for r in rows if tdefs[r["task"]].category == "agentic"]
    wins = [r for r in agents if r["score"]["score"] >= report.PASS_LINE]
    agent = dict(n=len(agents), passed=len(wins),
                 turns=_ratio(_sum_known(r.get("turns") for r in wins), len(wins)),
                 retries=_sum_known(r.get("n_retries") for r in agents),
                 **{k: _ratio(v, len(wins)) for k, v in _resources(agents, basis).items()})

    scores, revisions = defaultdict(list), defaultdict(list)
    for row in rows:
        tid = row["task"]
        scores[tid].append(row["score"]["score"])
        if row.get("task_hash") and row["task_hash"] == getattr(tdefs[tid], "content_hash", ""):
            revisions[tid].append(row["score"]["score"])
    repeated = [v for v in revisions.values() if len(v) > 1]
    flips = sum(min(v) < report.PASS_LINE <= max(v) for v in repeated)
    difficulty, context = defaultdict(list), defaultdict(list)
    for tid, values in scores.items():
        difficulty[tiers.get(tid, "other")].append(fmean(values))
        if tdefs[tid].category == "long-context" and (match := re.search(r"-(\d+)k$", tid)):
            context[int(match[1])].append(fmean(values))

    def group(label, values):
        return dict(label=label, score=fmean(values), n=len(values),
                    passed=sum(x >= report.PASS_LINE for x in values))

    levels = [group(k.title(), difficulty[k]) for k in ("easy", "other", *report.HARDENED_TIERS)
              if difficulty[k]]
    lengths = [group(f"{k}K", context[k]) for k in sorted(context)]
    peak = summary.get("peak_mib") if summary.get("local") else None
    wh = _sum_known(r.get("_energy_wh") for r in rows) if summary.get("local") else None
    mean = fmean(map(fmean, scores.values()))
    return dict(n=len(rows), passed=passed, failed=len(failed), breakdown=breakdown, basis=basis, total=total,
                lost=lost, per=per, share=share, usage=usage, agent=agent, levels=levels,
                lengths=lengths, repeated=len(repeated), flips=flips, tasks=len(scores),
                score=mean, peak=peak / 1024 if peak else None,
                per_gib=mean * 1024 / peak if peak else None, per_wh=_ratio(wh, passed),
                recovered=sum((r.get("n_retries") or 0) > 0 and r["score"]["score"] >= report.PASS_LINE
                              for r in rows))
