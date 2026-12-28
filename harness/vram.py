"""One dedicated-memory policy for load planning and static reports."""
import math
from statistics import median


DEFAULT_MIB = 32 * 1024
HEADROOM = .10


def default_budget_bytes():
    return int(DEFAULT_MIB * 2**20 * (1 - HEADROOM))


def _footprint_mib(fp, ctx):
    gb = fp["weights_gb"] + fp["kv_fixed_gb"] + fp["kv_per_tok_gb"] * ctx
    return gb * 1e9 / 1024**2


def records(name, root):
    from .util import read_json
    if root.is_dir():
        for rd in sorted(root.iterdir(), reverse=True):
            meta = read_json(rd / name / "model_meta.json", {})
            if meta:
                yield rd.name, read_json(rd / "run.json", {}), meta


def observations(fp, gpu_name, vram_mb, rows):
    """Whole-device peaks include the desktop. Never attribute a mixed run to one load."""

    if not (gpu_name and vram_mb and fp and fp.get("arch") and fp.get("quant") not in (None, "?")):
        return []
    if not fp.get("gguf_bytes"):
        return []
    current, legacy = {}, {}
    for rid, run, meta in rows:
        if not isinstance(meta, dict) or not meta.get("local") or meta.get("warmup_error"):
            continue
        if not meta.get("unloaded_others") or not meta.get("preload_ms"):
            continue
        if (not isinstance(run, dict) or not run.get("finished")
                or run.get("mode") != "serial" or run.get("crash")):
            continue
        env = run.get("env")
        if not isinstance(env, dict):
            continue
        recorded = str(env.get("gpu") or "")
        if not recorded.startswith(f"{gpu_name}, {vram_mb} MiB,"):
            continue
        info = meta.get("model_info") or {}
        if (not isinstance(info, dict) or info.get("arch") != fp["arch"]
                or info.get("quantization") != fp["quant"]):
            continue
        weights = meta.get("weights") or {}
        if (not isinstance(weights, dict) or weights.get("gguf_bytes", fp["gguf_bytes"]) != fp["gguf_bytes"]
                or meta.get("gguf_bytes", fp["gguf_bytes"]) != fp["gguf_bytes"]):
            continue
        if (fp.get("file") and weights.get("gguf_file")
                and weights["gguf_file"] != fp["file"]):
            continue
        slots = meta.get("parallel_predictions")
        if slots not in (None, 1):
            continue
        groups = meta.get("context_groups")
        if not isinstance(groups, list):
            continue
        for group in groups:
            if not isinstance(group, dict) or group.get("unstable") or group.get("unloaded") is False:
                continue
            actual = group.get("actual") or {}
            if not isinstance(actual, dict):
                continue
            placement = actual.get("placement")
            if placement == "partial" or actual.get("parallel") not in (None, 1):
                continue
            if group.get("gpu") != "max" and placement != "full":
                continue
            if actual.get("offload_kv_cache_to_gpu") is False:
                continue
            if actual.get("context_length") not in (None, group.get("ctx")):
                continue
            sample = group.get("telemetry")
            if not sample and len(groups) == 1 and "parallel_predictions" not in meta:
                sample = meta.get("gpu")
            if not isinstance(sample, dict):
                continue
            ctx, peak = group.get("ctx"), sample.get("vram_peak_mb")
            avg = sample.get("vram_avg_mb")
            if not all(isinstance(x, (int, float)) and math.isfinite(x) and x > 0
                       for x in (ctx, peak, avg, sample.get("n_samples"))):
                continue
            if sample["n_samples"] < 5 or not avg <= peak <= vram_mb:
                continue
            if ctx > (fp.get("native_ctx") or ctx) or peak - avg > vram_mb * .25:
                continue
            key = (str(group.get("load_id") or meta.get("timestamp") or rid), ctx)
            points = current if slots == 1 else legacy
            bg = group.get("background_mib")
            if type(bg) is not int or not 0 <= bg <= peak:
                bg = None
            base = _footprint_mib(fp, ctx)
            verified = (placement == "full" and actual.get("total_layers")
                        and (not fp.get("file") or weights.get("gguf_file") == fp["file"])
                        and actual.get("gpu_layers") == actual["total_layers"] and actual.get("context_length") == ctx
                        and actual.get("parallel") == 1 and info.get("weight_verified")
                        and meta.get("gguf_bytes") == fp["gguf_bytes"]
                        and actual.get("offload_kv_cache_to_gpu") is True
                        and slots == 1 and bg is not None and peak >= base)
            points[key] = dict(ctx=ctx, peak=peak, background=bg, verified=bool(verified),
                               extra=max(0, peak - base - (bg or 0)))
    return list((current or legacy).values())


def history(name, fp, gpu_name, vram_mb, runs_dir):
    return [(p["ctx"], p["extra"] + (p["background"] or 0))
            for p in observations(fp, gpu_name, vram_mb, records(name, runs_dir))]


def calibrated(model, fp, gpu, capacity, models, source):
    from . import gguf
    limit = min((x for x in (getattr(model, "context_length", None), fp.get("native_ctx"))
                 if x), default=None)
    fp = dict(fp, file=getattr(model, "gguf_file", None))
    data = dict(fp, limit=limit, capacity=capacity, device=gpu)
    if getattr(model, "quantization", None) and model.quantization != fp.get("quant"):
        return None
    if getattr(model, "gguf_bytes", None) and model.gguf_bytes != fp.get("gguf_bytes"):
        return None
    if not gpu or not capacity:
        return data
    points = observations(fp, gpu, capacity, source(model.name))
    group = getattr(model, "variant_group", "")
    if group and not points:
        for other in models():
            if (other.name == model.name or not other.local or other.variant_group != group
                    or not other.gguf_bytes or other.quantization == fp.get("quant")):
                continue
            try:
                alt = gguf.footprint(other.weight_id)
            except (OSError, ValueError):
                continue
            fields = ("arch", "kv_fixed_gb", "kv_per_tok_gb", "native_ctx")
            if (not alt or other.gguf_bytes != alt.get("gguf_bytes")
                    or other.quantization != alt.get("quant")
                    or any(alt.get(k) != fp.get(k) for k in fields)):
                continue
            alt = dict(alt, file=getattr(other, "gguf_file", None))
            for point in observations(alt, gpu, capacity, source(other.name)):
                points.append(dict(point, sibling=other.quantization, verified=False))
    return dict(data, points=points)


def estimate(fp, ctx, vram_mb=None, background=None):
    base = _footprint_mib(fp, ctx)
    points = fp.get("points") or [dict(ctx=c, extra=e) for c, e in fp.get("observations", [])]
    exact = [p for p in points if p["ctx"] == ctx]
    selected = exact or points
    confirmed = [p for p in exact if p.get("verified")]
    if confirmed:
        selected = confirmed
    elif selected and any(p.get("background") is not None for p in selected):
        selected = [p for p in selected if p.get("background") is not None]

    def adjusted(p):
        if p.get("background") is None:
            return max(background or 0, p["extra"])
        return p["extra"] + (p["background"] if background is None else background)
    overhead = median(map(adjusted, selected)) if selected else background or 0
    margin = overhead + 1024 if selected or background is not None else 0
    required = math.ceil(max(base / (1 - HEADROOM), base + margin))
    capacity = vram_mb or fp.get("capacity")
    reserve = max((capacity or 0) * HEADROOM, margin)
    spill = max(0, base + overhead - capacity) if capacity else None
    fits = capacity and required <= capacity
    limit = fp.get("limit") or fp.get("native_ctx")
    sibling = bool(selected and selected[0].get("sibling"))
    verified = bool(confirmed and capacity and capacity == fp.get("capacity"))
    basis = ("related quant" if sibling else "same context" if exact else
             "same model" if selected else "GGUF")
    status = ("Insufficient context" if limit and ctx > limit else
              "Partial offload expected" if capacity and not fits else
              "Verified fit" if verified else "Estimated fit")
    peaks = [p["peak"] for p in selected if exact and p.get("peak") and not sibling]
    pressure = max(0, base + reserve - capacity) if capacity else None
    return dict(ctx=ctx, base_mib=round(base), overhead_mib=round(overhead),
                ram_mib=math.ceil(pressure) if pressure is not None else None,
                samples=len(selected), basis=basis, reserve_mib=round(reserve),
                predicted_mib=round(base + overhead), required_mib=required,
                peak_mib=max(peaks, default=None), capacity_mib=capacity,
                spill_mib=math.ceil(spill) if spill is not None else None,
                confidence="high" if verified else "medium" if exact and not sibling else "low",
                status=status, offload="max" if fits else "auto")


def required_gib(fp, ctx):
    if not fp:
        return None
    e = estimate(fp, ctx)
    if e["status"] == "Insufficient context":
        return None
    return e["required_mib"] / 1024


def placement_speed(runs):
    """Compare generation rates only within matched, observed load conditions."""
    from collections import defaultdict
    import json
    groups = defaultdict(lambda: defaultdict(list))
    for run in runs:
        manifest = run.get("manifest") or {}
        gpu = (manifest.get("env") or {}).get("gpu")
        if not gpu or not manifest.get("finished") or manifest.get("crash") or manifest.get("mode") != "serial":
            continue
        for row in run["results"]:
            actual = (row.get("hardware") or {}).get("actual") or {}
            placement = actual.get("placement")
            if placement not in ("full", "partial"):
                continue
            layers, total = actual.get("gpu_layers"), actual.get("total_layers")
            if (type(layers) is not int or type(total) is not int or not 0 <= layers <= total
                    or (layers == total) != (placement == "full")):
                continue
            w = row.get("weights") or {}
            model = row["model"]
            budget = ((manifest.get("model_sampling") or {}).get(model) or {}).get("max_tokens")
            speed = row.get("effective_tokens_per_sec")
            if (not w.get("verified") or not budget or not row.get("task_hash")
                    or not w.get("gguf_file") or not w.get("gguf_bytes") or not w.get("quantization")
                    or not actual.get("runtime_build") or not actual.get("context_length")
                    or not actual.get("total_layers") or actual.get("parallel") != 1
                    or actual.get("offload_kv_cache_to_gpu") is not True
                    or actual.get("flash_attention") is None or not actual.get("eval_batch_size")
                    or row.get("sampling_used") is None or row.get("n_retries") != 0
                    or row.get("status") != "ok" or not speed or speed <= 0):
                continue
            key = (model, row["task"], row["task_hash"], gpu, w["gguf_file"], w["gguf_bytes"],
                   w["quantization"], budget, row.get("thinking_off"), row.get("effort_used"),
                   row.get("agent_harness"), json.dumps(row["sampling_used"], sort_keys=True),
                   actual["runtime_build"], actual["context_length"], actual["total_layers"],
                   actual["flash_attention"], actual["eval_batch_size"], actual.get("num_experts"))
            groups[key][placement].append(speed)
    ratios = defaultdict(list)
    for key, speeds in groups.items():
        if speeds["partial"] and speeds["full"]:
            ratios[key[0]].append(median(speeds["partial"]) / median(speeds["full"]))
    return {m: f"{(median(values) - 1) * 100:+.1f}% tok/s · {len(values)} matched conditions"
            for m, values in ratios.items()}
