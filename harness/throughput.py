"""Pool counts and durations from matching requests. Never average request rates."""
from math import isfinite


def _positive(value):
    return type(value) in (int, float) and isfinite(value) and value > 0


def runtime_timings(data):
    """Keep only backend-reported phase counters, never inferred TTFT splits."""
    raw = data.get("timings")
    result = {}
    if isinstance(raw, dict):
        for phase in ("prompt", "predicted"):
            n, ms = raw.get(phase + "_n"), raw.get(phase + "_ms")
            if type(n) is int and n > 0 and _positive(ms):
                result[phase + "_n"] = n
                result[phase + "_ms"] = ms
    return result


def rates(attempts):
    output = elapsed = decoded = decode_ms = prompt = prompt_ms = 0
    measured = total = 0
    for a in attempts:
        total += 1
        ms, n = a.get("total_ms"), a.get("over_cap_tokens") or a.get("tokens_out")
        if not _positive(ms) or type(n) is not int or n < 0:
            continue
        measured += 1
        output += n
        elapsed += ms
        t = runtime_timings(a)
        if 1 < t.get("predicted_n", 0) <= n and t["predicted_ms"] <= ms:
            decoded += t["predicted_n"]
            decode_ms += t["predicted_ms"]
        if t.get("prompt_n") and t["prompt_ms"] <= ms:
            size, cached = a.get("tokens_in"), a.get("cache_read_tokens") or 0
            if type(size) is int and type(cached) is int and 0 <= cached <= size - t["prompt_n"]:
                prompt += t["prompt_n"]
                prompt_ms += t["prompt_ms"]
    return dict(effective_tokens_per_sec=1000 * output / elapsed if elapsed else None,
                timed_output_tokens=output, request_ms=elapsed,
                gen_tokens_per_sec=1000 * decoded / decode_ms if decode_ms else None,
                prefill_tokens_per_sec=1000 * prompt / prompt_ms if prompt_ms else None,
                timed_requests=measured, total_requests=total)


def pooled(rows):
    return rates(a for r in rows for a in r.get("attempts") or ())


def refresh(row):
    attempts = row.get("attempts") or ()
    row.update(rates(attempts))
    if attempts and all("retry_index" in a for a in attempts):
        row["n_retries"] = sum(a["retry_index"] > 0 for a in attempts)
    elif attempts and row.get("turns") == 0 and row.get("status") == "error":
        row["n_retries"] = len(attempts) - 1
    for a in attempts:
        n = a.get("over_cap_tokens") or a.get("tokens_out")
        if n is not None and (a.get("reasoning_tokens") or 0) > n:
            a["reasoning_tokens"] = row["reasoning_tokens"] = None
    return row
