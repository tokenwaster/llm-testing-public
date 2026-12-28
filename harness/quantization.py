"""Local GGUF identity and comparisons. Saved run files are never rewritten."""
from collections import defaultdict
from pathlib import Path
import re
from statistics import fmean, pstdev

from . import config, gguf, throughput
from .util import read_json


class WeightError(ValueError):
    pass


def precision(value):
    if isinstance(value, dict):
        value = value.get("name")
    text = str(value or "").strip().upper()
    return text if re.fullmatch(r"[A-Z0-9][A-Z0-9_.-]{0,31}", text) else ""


def recorded(row):
    meta = row.get("model_meta") or {}
    info = meta.get("model_info") or {}
    return precision((row.get("weights") or {}).get("quantization") or info.get("quantization"))


def group_key(relative, quant):
    path = Path(relative)
    stem = re.sub(r"[-_.]" + re.escape(quant) + r"$", "", path.stem, flags=re.I)
    return (path.parent.as_posix() + "/" + stem).casefold()


def catalog():
    index = gguf._MODELS_DIR.parent / ".internal" / "model-index-cache.json"
    result = {}
    for item in (read_json(index, {}) or {}).get("models", []):
        if not isinstance(item, dict) or item.get("deviceIdentifier") or item.get("domain") != "llm":
            continue
        entry = item.get("entryPoint") or {}
        path = Path(entry.get("absPath") or "")
        if path.suffix.lower() != ".gguf" or "mmproj" in path.name.lower() or not path.is_file():
            continue
        try:
            relative = path.resolve().relative_to(gguf._MODELS_DIR.resolve()).as_posix()
        except ValueError:
            continue
        quant = precision(item.get("quant"))
        if not quant and item.get("indexedModelIdentifier") == relative:
            quant = gguf.nemotron_precision(gguf.read_meta(path))
        if not quant or entry.get("sizeBytes", path.stat().st_size) != path.stat().st_size:
            continue
        record = result.setdefault(path, dict(gguf_file=relative, quantization=quant,
                                               gguf_bytes=path.stat().st_size,
                                               variant_group=group_key(relative, quant), aliases=set(),
                                               sizes={path.stat().st_size}))
        if isinstance(item.get("sizeBytes"), int):
            record["sizes"].add(item["sizeBytes"])
        record["aliases"].update(x for x in (item.get("defaultIdentifier"),
                                             item.get("indexedModelIdentifier"),
                                             *(item.get("autoIdentifiers") or [])) if isinstance(x, str))
    return result


def pin_fields(record):
    return {k: record[k] for k in ("gguf_file", "gguf_bytes", "quantization", "variant_group")}


def pinned_path(model):
    if not isinstance(model.gguf_file, str) or Path(model.gguf_file).anchor or ".." in Path(model.gguf_file).parts:
        raise WeightError("A relative GGUF path is required.")
    try:
        path = (gguf._MODELS_DIR / model.gguf_file).resolve()
    except OSError as exc:
        raise WeightError("Pinned GGUF path is unavailable") from exc
    if (not model.gguf_file or not path.is_relative_to(gguf._MODELS_DIR.resolve())
            or path.suffix.lower() != ".gguf" or not path.is_file()):
        raise WeightError("Pinned GGUF missing. Sync the installed variant under its own name.")
    try:
        size = path.stat().st_size
    except OSError as exc:
        raise WeightError("Pinned GGUF cannot be read") from exc
    if not model.gguf_bytes or size != model.gguf_bytes:
        raise WeightError("Pinned GGUF size changed. Review this file before testing.")
    return path


def check_pin(model, root=None):
    expected = precision(model.quantization)
    if not expected:
        raise WeightError("Missing quantization pin. Sync local weights before testing.")
    path = pinned_path(model)
    match = catalog().get(path)
    if not match or match["quantization"] != expected or match["variant_group"] != model.variant_group:
        raise WeightError("LM Studio index does not match the pinned GGUF and precision.")
    for folder in (root or config.RUNS_DIR).glob("*/" + model.name):
        meta = folder / "model_meta.json"
        saved = read_json(meta, {}) or {}
        if not saved and next(folder.glob("*/score.json"), None):
            raise WeightError("Historical model metadata missing. Use a new registry name.")
        receipt = saved.get("weights") or {}
        old = recorded({"model_meta": saved})
        old_file = receipt.get("gguf_file")
        old_bytes = receipt.get("gguf_bytes") or saved.get("gguf_bytes")
        if receipt.get("verified") is True:
            quant = precision(receipt.get("quantization"))
            if old and quant and old != quant:
                raise WeightError("Conflicting precision in saved model metadata and verified weights.")
            if old_file and receipt.get("gguf_bytes"):
                old = old or quant
        if saved.get("local") and not old and not saved.get("warmup_error"):
            raise WeightError("A prior local result has no recorded precision. Use a new registry name.")
        if ((old and old != expected) or (old_file and old_file != model.gguf_file)
                or (old_bytes and old_bytes != model.gguf_bytes)):
            raise WeightError("Saved weights differ. Register a separate variant to preserve history.")
    exact = model.model == model.gguf_file and gguf.nemotron_precision(gguf.read_meta(path)) == expected
    if (not (model.model.casefold().endswith("@" + expected.casefold()) or exact)
            or model.model.casefold() not in {alias.casefold() for alias in match["aliases"]}
            or gguf.find_gguf(model.model, exact=True) != path):
        raise WeightError("Configured model ID is ambiguous or does not match the pinned file.")
    return match


def base_name(name, quant):
    suffix = "-" + quant.lower()
    return name[:-len(suffix)] if quant and name.lower().endswith(suffix) else name


def display_name(model):
    from .experience import model_label
    if not model.local or not model.quantization:
        return model_label(model.name)
    return f"{model_label(base_name(model.name, model.quantization))} · {model.quantization}"


def report_name(name, quant):
    from .experience import model_name
    if not quant:
        return model_name(name)
    return f"{model_name(base_name(name, quant))} · {quant}"


def result_name(row):
    name = row["model"]
    if not (row.get("model_meta") or {}).get("local"):
        return name
    return report_name(row.get("receipt_model") or name, recorded(row) or "unverified")


def label(model):
    if not model or not model.local:
        return ""
    q = model.quantization or "unverified"
    size = f" · {model.gguf_bytes / 1e9:.2f} GB" if model.gguf_bytes else ""
    return f"GGUF · {q}{size}"


def isolate_history(runs):
    """Separate conflicting receipts in memory while preserving their original paths."""
    groups = defaultdict(set)
    for run in runs:
        for row in run["results"]:
            if (row.get("model_meta") or {}).get("local") or row.get("weights"):
                groups[row["model"]].add(recorded(row) or "unknown")
    mixed = {m for m, values in groups.items() if len(values) > 1}
    if not mixed:
        return
    for run in runs:
        aliases = {}
        for row in run["results"]:
            original = row["model"]
            if original in mixed:
                name = original + "--recorded-" + (recorded(row) or "unknown").lower()
                row.update(model=name, receipt_model=original)
                aliases.setdefault(original, set()).add(name)
        if aliases:
            manifest = run["manifest"]
            manifest["models"] = [n for m in manifest.get("models", []) for n in sorted(aliases.get(m, {m}))]
            if "model_sampling" in manifest:
                manifest["model_sampling"] = {n: v for m, v in manifest["model_sampling"].items()
                                              for n in aliases.get(m, {m})}


def describe(rows):
    quants = {recorded(r) for r in rows}
    quants.discard("")
    if not quants:
        return "Precision not recorded"
    sizes = {(r.get("weights") or {}).get("gguf_bytes") or
             (r.get("model_meta") or {}).get("gguf_bytes") for r in rows}
    size = next(iter(sizes)) if len(sizes) == 1 else None
    label = "GGUF · " + ", ".join(sorted(quants))
    if size:
        label += f" · {size / 1e9:.2f} GB"
    if not all((row.get("weights") or {}).get("verified") for row in rows):
        label += " · legacy"
    return label


def _bits(quant):
    """Only order known GGUF precision classes. File size alone is not precision."""
    match = re.fullmatch(r"(?:I?Q|MXFP|NVFP|BF|F|FP)(\d+)(?:_[A-Z0-9_]+)?", quant)
    return int(match[1]) if match else None


def task_effects(pairs):
    """Average paired changes within a model first, then equally across models."""
    by_task = defaultdict(lambda: defaultdict(list))
    examples = defaultdict(list)
    for pair in pairs:
        a, b = pair["left"], pair["right"]
        lo, hi = _bits(a["quant"]), _bits(b["quant"])
        if not lo or not hi or lo == hi:
            continue
        direction = 1 if hi > lo else -1
        for c in pair["changes"]:
            delta = direction * c["delta"]
            by_task[c["task"]][pair["group"]].append(delta)
            examples[c["task"]].append((delta, pair["key"]))
    rows = []
    for task, groups in by_task.items():
        values = [fmean(changes) for changes in groups.values()]
        mean = fmean(values)
        example = (max if mean >= 0 else min)(examples[task])
        rows.append(dict(task=task, delta=mean, models=len(values), pairs=len(examples[task]),
                         up=sum(v > 0 for v in values), down=sum(v < 0 for v in values),
                         flat=values.count(0), key=example[1]))
    return sorted(rows, key=lambda r: (-r["delta"], r["task"]))


def _trial(row, condition):
    from .report import _fmt_score, _receipt_url
    from .render_cache import digest
    run, model, task = row["run_id"], row.get("receipt_model") or row["model"], row["task"]
    return dict(run=run, score=_fmt_score(row["score"]["score"]),
                context=condition[-1] if condition else (row.get("context") or {}).get("loaded"),
                receipt=_receipt_url(run, model, task), asset=digest(run, model, task),
                condition=digest(condition) if condition else None)


def _matched_trials(left, right):
    """Keep every repeat for each shared setting, without multiplying rows."""
    groups = []
    for trials in (left, right):
        by_setting = defaultdict(list)
        for condition, row in trials:
            if condition is not None:
                by_setting[condition].append(row)
        groups.append(by_setting)
    return [(rows, groups[1][setting]) for setting, rows in groups[0].items()
            if setting in groups[1]]


def _task_mean(matches, side, metric):
    means = []
    for match in matches:
        values = [metric(row) for row in match[side]]
        if None in values:
            return None
        means.append(fmean(values))
    return fmean(means)


def _output_pair(a, b, members, trials, paired, key):
    tasks = {}
    for tid in sorted(trials[a].keys() & trials[b].keys()):
        sides = []
        for model in (a, b):
            entries = trials[model][tid]
            sides.append([_trial(row, cond) for cond, row in sorted(
                entries, key=lambda x: x[1]["run_id"], reverse=True)])
        shared = {r["condition"] for r in sides[0] if r["condition"]} & {
            r["condition"] for r in sides[1]}
        for side in sides:
            for trial in side:
                trial["eligible"] = trial["condition"] in shared
        tasks[tid] = dict(left=sides[0], right=sides[1], matched=tid in paired)
    unmatched = [tid for tid in tasks if tid not in paired]
    return dict(key=key, tasks=tasks, unmatched=unmatched, left=report_name(a, members[a]["quantization"]),
                right=report_name(b, members[b]["quantization"]), a=a, b=b)


def output_events(path, public):
    """Return only assistant output. Tool results, prompts and request metadata stay out."""
    import json
    from .boundary import _scrub
    events = []
    try:
        with path.open(encoding="utf-8") as lines:
            for line in lines:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(row, dict) or row.get("event") != "response":
                    continue
                text = row.get("text")
                text = text if isinstance(text, str) else ""
                calls = row.get("tool_calls") or []
                if isinstance(calls, list) and calls:
                    text += ("\n\n" if text else "") + json.dumps(calls, ensure_ascii=False, indent=2)
                if public:
                    text = _scrub(text.encode("utf-8", "replace"))[0].decode("utf-8")
                attempt = row.get("attempt")
                stop = row.get("stop_reason")
                events.append(dict(text=text, attempt=attempt if type(attempt) is int else None,
                                   stop=stop if isinstance(stop, str) and re.fullmatch(r"[a-z_]{1,32}", stop) else None))
    except (OSError, UnicodeError):
        return []
    return events


def write_outputs(root, out, views, pages, save, public):
    """One lazy asset per trial, shared across all pairs and comparison URLs."""
    import json
    from .render_cache import stamp
    done = set()
    folder = out / "assets" / "quant"
    for view in views:
        for tid, task in view["tasks"].items():
            for side, name in (("left", view["a"]), ("right", view["b"])):
                model = name.split("--recorded-", 1)[0]
                for trial in task[side]:
                    key = trial["asset"]
                    if key in done:
                        continue
                    done.add(key)
                    parts = (trial["run"], model, tid)
                    if any(not re.fullmatch(r"[\w.-]+", x) or x in (".", "..") for x in parts):
                        continue
                    source = root.joinpath(*parts, "transcript.jsonl")
                    if not source.resolve().is_relative_to(root.resolve()):
                        continue
                    target = folder / (key + ".json")
                    if pages.current(target, key, stamp(source), public):
                        continue
                    folder.mkdir(parents=True, exist_ok=True)
                    events = output_events(source, public)
                    save(target, json.dumps(events, ensure_ascii=False, separators=(",", ":")))


def _sweep_change(trials, paired, side):
    """Compare one matched sweep to its most recent earlier sweep at another window."""
    chosen = {}
    for tid, matches in paired.items():
        rows = [row for match in matches for row in match[side]]
        if len(rows) != 1:
            return None
        chosen[tid] = rows[0]
    runs = {row["run_id"] for row in chosen.values()}
    if len(runs) != 1:
        return None
    current = runs.pop()
    previous = defaultdict(dict)
    windows = set()
    for tid, row in chosen.items():
        settings = next(key for key, entry in trials[tid] if entry is row)
        windows.add(settings[-1])
        for key, entry in trials[tid]:
            if (key and entry["run_id"] < current and key[:-1] == settings[:-1]
                    and key[-1] != settings[-1]):
                previous[entry["run_id"]][tid] = (key[-1], entry["score"]["score"])
    if len(windows) != 1:
        return None
    for rid in sorted(previous, reverse=True):
        old = previous[rid]
        if len(old) == len(chosen) and len({ctx for ctx, _ in old.values()}) == 1:
            before = fmean(value for _, value in old.values())
            after = fmean(row["score"]["score"] for row in chosen.values())
            return dict(before=before, after=after, first=rid, last=current,
                        old_ctx=next(iter(old.values()))[0], new_ctx=windows.pop(),
                        changed=sum(old[tid][1] != row["score"]["score"] for tid, row in chosen.items()))


def sweep_examples(pairs, task_count):
    """One contrast per model family, restricted to the two documented comparisons."""
    examples = []
    for pair in pairs:
        a, b = pair["left"], pair["right"]
        if pair["count"] != task_count:
            continue
        ids = (a["model"], b["model"])
        if ids == ("lfm3-1.7b-q4_k_m", "lfm3-1.7b-bf16"):
            side, label = b, "LFM3 1.7B BF16"
        elif ids == ("bienenelfe-mini-q4_k_m", "bienenelfe-mini-q6_k"):
            side, label = a, "Bienenelfe Mini Q4_K_M"
        else:
            continue
        if change := side.get("sweep_change"):
            examples.append(dict(**change, label=label, gap=abs(pair["delta"]),
                                 shift=change["after"] - change["before"],
                                 precisions=f"{a['quant']} vs {b['quant']}"))
    return examples


def comparisons(task_data, tdefs, runs, frontier, hidden=(), *, views=None):
    """Only compare verified trials on the same task revision and recorded settings."""
    from itertools import combinations
    from .render_cache import digest
    from .report import _energy_usd, _fmt_score, _slug_name

    manifests = {r["run_id"]: r["manifest"] for r in runs}
    groups = defaultdict(dict)
    identities = defaultdict(set)
    trials = defaultdict(lambda: defaultdict(list))
    for tid, info in task_data.items():
        if tid not in tdefs:
            continue
        for row in info["history"]:
            m = row["model"]
            w = row.get("weights") or {}
            s = row.get("score") or {}
            if (m in hidden or row.get("receipt_model") in hidden
                    or not w.get("verified") or not w.get("variant_group")
                    or not recorded(row) or not w.get("gguf_bytes") or not w.get("gguf_file")
                    or s.get("status") != "scored" or s.get("score") is None):
                continue
            if (not isinstance(w.get("quantization"), str) or recorded(row) != w["quantization"]
                    or not isinstance(w["gguf_bytes"], int) or w["gguf_bytes"] <= 0):
                continue
            if not (row.get("model_meta") or {}).get("local"):
                continue
            identities[m].add((w["variant_group"], w["gguf_file"], w["gguf_bytes"], w["quantization"]))
            groups[w["variant_group"]][m] = w
            manifest = manifests[row["run_id"]]
            spec = (manifest.get("model_sampling") or {}).get(m) or {}
            budget = spec.get("max_tokens")
            task_hash = row.get("task_hash")
            if not task_hash or task_hash != tdefs[tid].content_hash:
                continue
            if s.get("graded_task_hash", task_hash) != task_hash:
                continue
            env = manifest.get("env") or {}
            if (not budget or not env.get("gpu") or not manifest.get("mode") or row.get("sampling_used") is None
                    or not (row.get("context") or {}).get("loaded")):
                trials[m][tid].append((None, row))
                continue
            condition = (task_hash, budget, tuple(sorted(row["sampling_used"].items())),
                         manifest.get("suite_version", "").rsplit(".", 1)[0],
                         row.get("thinking_off"), row.get("effort_used"), manifest["mode"],
                         env["gpu"], row.get("agent_harness"), row.get("cli_tool_parser"),
                         (row.get("context") or {}).get("loaded"))
            trials[m][tid].append((condition, row))
    pairs = []
    for group, members in sorted(groups.items()):
        for a, b in combinations(sorted(members, key=lambda m: (members[m]["gguf_bytes"], m)), 2):
            if len(identities[a]) != 1 or len(identities[b]) != 1:
                continue
            if (members[a]["quantization"] == members[b]["quantization"]
                    or members[a]["gguf_file"] == members[b]["gguf_file"]):
                continue
            paired = {}
            for tid in sorted(trials[a].keys() & trials[b].keys()):
                matches = _matched_trials(trials[a][tid], trials[b][tid])
                if matches:
                    paired[tid] = matches
            key = digest(group, a, b)[:20]
            if views is not None and trials[a].keys() & trials[b].keys():
                views.append(_output_pair(a, b, members, trials, paired, key))
            if not paired:
                continue

            def score(row):
                return row["score"]["score"]

            def summarize(index, name):
                def values(fn, subset=None):
                    result = []
                    for tid, matches in paired.items():
                        if subset is not None and tid not in subset:
                            continue
                        value = _task_mean(matches, index, fn)
                        if value is None:
                            return []
                        result.append(value)
                    return result

                samples = [match[index] for matches in paired.values() for match in matches]
                means = values(score)
                front = values(score, frontier)
                timed = {id(e): throughput.pooled([e]) for group in samples for e in group}
                tokens = values(lambda e: timed[id(e)]["timed_output_tokens"]
                                if timed[id(e)]["timed_requests"] else None)
                elapsed = values(lambda e: timed[id(e)]["request_ms"])
                speed = 1000 * sum(tokens) / sum(elapsed) if tokens and sum(elapsed) else None
                energy = values(lambda e: e.get("_energy_wh"))
                reasoning = values(lambda e: e.get("reasoning_tokens"))
                walls = values(lambda e: e.get("wall_ms"))
                peak = values(lambda e: ((e.get("model_meta") or {}).get("gpu") or {}).get("vram_peak_mb"))
                shared_gpu = any(e["run_id"] == "2026-12-24_170240" and name == "lfm3-1.7b"
                                 for group in samples for e in group)
                repeats = [pstdev(score(e) for e in group) for group in samples if len(group) > 1]
                repeated = sum(any(len(match[index]) > 1 for match in matches) for matches in paired.values())
                size = members[name]["gguf_bytes"] / 2**30
                avg = fmean(means)
                return dict(name=report_name(name, members[name]["quantization"]), model=name, slug=_slug_name(name),
                            quant=members[name]["quantization"], size=size, mean=avg,
                            score=_fmt_score(avg), frontier=_fmt_score(fmean(front)) if front else "—",
                            speed=speed, energy=sum(energy) if energy else None,
                            electricity=(_energy_usd(sum(energy)) or None) if energy else None,
                            wall=sum(walls)/1000 if walls else None,
                            reasoning=round(sum(reasoning)) if reasoning else None,
                            peak=max(e["model_meta"]["gpu"]["vram_peak_mb"] for group in samples
                                     for e in group)/1024 if peak else None,
                            repeated=repeated, sigma=fmean(repeats) if repeats else None,
                            passed=sum(v >= .8 for v in means), efficiency=avg / size,
                            shared_gpu=shared_gpu,
                            web_passes=sum(v >= .8 for tid, v in zip(paired, means) if tid.startswith("web-")),
                            sweep_change=_sweep_change(trials[name], paired, index)
                            if len(paired) == len(tdefs) else None,
                            loops=sum(any(a.get("error_kind") == "repetition_loop" for a in e.get("attempts", []))
                                      for group in samples for e in group),
                            samples=sum(map(len, samples)))
            left, right = summarize(0, a), summarize(1, b)
            changes = []
            for tid, matches in paired.items():
                x, y = (_task_mean(matches, i, score) for i in (0, 1))
                changes.append(dict(task=tid, left=_fmt_score(x), right=_fmt_score(y), delta=y-x))
            changes.sort(key=lambda c: -abs(c["delta"]))
            pairs.append(dict(left=left, right=right, count=len(paired), group=group, key=key,
                              up=sum(c["delta"] > 0 for c in changes),
                              down=sum(c["delta"] < 0 for c in changes),
                              flat=sum(c["delta"] == 0 for c in changes),
                              front=len(set(frontier) & paired.keys()), changes=changes,
                              delta=right["mean"]-left["mean"], size_delta=right["size"]/left["size"]-1))
    return pairs


def finding(pair):
    """Select a supported observation, never a causal claim about precision."""
    a, b = pair["left"], pair["right"]
    task = pair["changes"][0]
    if task["delta"]:
        return f"{task['task']} · {task['left']} → {task['right']}"
    if a["loops"] * b["samples"] != b["loops"] * a["samples"]:
        return (f"Repetition loops in {a['loops']}/{a['samples']} vs "
                f"{b['loops']}/{b['samples']} trials.")
    if a["reasoning"] != b["reasoning"] and None not in (a["reasoning"], b["reasoning"]):
        return f"Reasoning tokens · {a['reasoning']:,} vs {b['reasoning']:,}"
    if a["energy"] and b["energy"] and a["energy"] != b["energy"]:
        return f"Allocated GPU energy · {a['energy']:.2f} vs {b['energy']:.2f} Wh"
    return "All matched task scores were equal."
