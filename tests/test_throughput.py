import json
from unittest.mock import Mock

import httpx
import pytest

from harness import adapters, registry, report, throughput


@pytest.mark.parametrize("output,elapsed,first,expected", [
    (2442, 3371.9, 3367.3, 724.22),
    (39115, 68785.7, 68722.9, 568.65),
])
def test_buffered_reasoning_uses_whole_request(output, elapsed, first, expected):
    a = dict(tokens_out=output, total_ms=elapsed, ttft_ms=first, tokens_in=31405)
    rates = throughput.rates([a])
    assert rates["effective_tokens_per_sec"] == pytest.approx(expected, abs=.05)
    assert rates["gen_tokens_per_sec"] is rates["prefill_tokens_per_sec"] is None


def test_cached_input_and_missing_or_impossible_measurements():
    a = dict(tokens_out=100, tokens_in=183480, cache_read_tokens=183476,
             ttft_ms=276.1, total_ms=1000)
    for times in ({}, dict(prompt_n=183480, prompt_ms=276.1), dict(prompt_n=4, prompt_ms=0),
                  dict(prompt_n=4, prompt_ms=2000)):
        assert throughput.rates([dict(a, timings=times)])["prefill_tokens_per_sec"] is None
    a["timings"] = dict(prompt_n=4, prompt_ms=100, predicted_n=99, predicted_ms=900)
    rates = throughput.rates([a, dict(total_ms=200), dict(tokens_out=9000, total_ms=0),
                              dict(tokens_out=1, total_ms=float("nan"))])
    assert rates["timed_requests"] == 1 and rates["total_requests"] == 4
    assert rates["effective_tokens_per_sec"] == 100
    assert rates["prefill_tokens_per_sec"] == 40
    assert rates["gen_tokens_per_sec"] == 110


def test_retries_caps_and_missing_telemetry():
    a = dict(tokens_out=50, over_cap_tokens=100, total_ms=3000, retry_index=0)
    b = dict(tokens_out=100, total_ms=1000, retry_index=1, reasoning_tokens=101)
    row = throughput.refresh(dict(attempts=[a, b], reasoning_tokens=101))
    assert row["effective_tokens_per_sec"] == 50
    assert row["reasoning_tokens"] is None and row["n_retries"] == 1
    assert throughput.refresh(dict(gen_tokens_per_sec=99999))["effective_tokens_per_sec"] is None
    assert throughput.refresh(dict(turns=0, status="error", attempts=[{}]))["n_retries"] == 0


def test_aggregate_pools_elapsed_time_and_preserves_equal_task_scoring(monkeypatch):
    monkeypatch.setattr(report, "_registry", lambda: {})
    monkeypatch.setattr(report, "_EQUIV_MODELS", {})
    def row(name, task, ms, score):
        return dict(model="fixture", task=task, run_id=name, category="math", tokens_in=1,
                    tokens_out=100, attempts=[dict(tokens_out=100, total_ms=ms)], n_attempts=1,
                    n_retries=0, status="ok", wall_ms=ms+200, score=dict(status="scored", score=score))
    a = report._aggregate([row("r1", "a", 100, 1), row("r2", "a", 1900, 0)])
    b = report._aggregate([row("r1", "b", 4000, 1)])
    summary = report._summarize([a, b])
    assert a["effective_tokens_per_sec"] == 100
    assert summary["tps_val"] == 50 and summary["avg_score_val"] == .75
    assert summary["tries"] == 3 and summary["att_per_pass_val"] == 1.5
    assert summary["timing_coverage"] == "3/3"
    assert report._att_per_pass([row("r", "a", 100, .9999)])["n_perfect"] == 0
    assert report._pearson(dict.fromkeys(range(8), 1), dict.fromkeys(range(8), 1)) is None


@pytest.mark.parametrize("stream", [True, False])
def test_runtime_phase_counters_survive_adapter(monkeypatch, stream):
    adapter = adapters.make_adapter(registry.Model("fixture", "openai", "fixture", stream=stream))
    timings = dict(prompt_n=9, prompt_ms=40, predicted_n=3, predicted_ms=55)
    data = dict(usage=dict(prompt_tokens=9, completion_tokens=4), timings=dict(timings, extra="ignored"),
                choices=[dict(message=dict(content="ok"), delta=dict(content="ok"), finish_reason="stop")])
    if stream:
        stream_response = Mock()
        stream_response.__enter__ = Mock(return_value=httpx.Response(200, text="data: " + json.dumps(data)))
        stream_response.__exit__ = Mock(return_value=False)
        monkeypatch.setattr(httpx, "stream", lambda *a, **kw: stream_response)
    else:
        monkeypatch.setattr(adapter, "_post", lambda *a, **kw: httpx.Response(200, json=data))
    assert adapter.chat([dict(role="user", content="fixture")]).timings == timings
