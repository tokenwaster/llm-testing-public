"""At a deadline, an open stream is not proof the model was still generating:
OpenRouter keeps sending keep-alive lines while the provider delivers nothing.
The timeout records when tokens last arrived so the two can be told apart."""
import json

import pytest

from harness import adapters, assess
from harness.adapters import AdapterError
from harness.registry import Model


class _Clock:
    def __init__(self):
        self.ms = 0.0

    def __call__(self):
        return self.ms


class _Stream:
    """Each item is (seconds_since_start, line)."""

    def __init__(self, clock, events):
        self.clock, self.events, self.status_code = clock, events, 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def iter_lines(self):
        for t, line in self.events:
            self.clock.ms = t * 1000
            yield line


_N = [0]


def _tok(n_chars):
    _N[0] += 1
    text = " ".join(f"step{_N[0]}x{i}" for i in range(n_chars // 10 + 1))[:n_chars]
    return "data: " + json.dumps({"choices": [{"delta": {"reasoning_content": text}}]})


KEEPALIVE = ": OPENROUTER PROCESSING"


def _run(monkeypatch, events, timeout_s=300):
    clock = _Clock()
    monkeypatch.setattr(adapters, "now_ms", clock)
    monkeypatch.setattr(adapters.httpx, "stream",
                        lambda *a, **k: _Stream(clock, events))
    ad = adapters.OpenAICompatAdapter(
        Model(name="m", provider="openai", model="x",
              base_url="http://localhost:1234/v1", local=True))
    with pytest.raises(AdapterError) as e:
        ad._chat_stream({"model": "x", "messages": []}, timeout_s=timeout_s)
    return e.value


def test_a_stream_that_stopped_delivering_is_labelled_stalled(monkeypatch):
    events = [(t, _tok(100)) for t in range(1, 101)]
    events += [(t, KEEPALIVE) for t in range(110, 311, 10)]
    err = _run(monkeypatch, events)
    assert err.kind == "think_timeout" and not err.retryable
    assert err.stream["stalled"] is True
    assert err.stream["last_token_s"] == 100.0
    assert err.stream["silent_tail_s"] >= 200
    assert "stream stalled" in str(err)
    assert not str(err).startswith("still generating")


def test_tokens_arriving_at_the_deadline_is_a_model_timeout(monkeypatch):
    events = [(t, _tok(100)) for t in range(1, 311)]
    err = _run(monkeypatch, events)
    assert err.stream["stalled"] is False
    assert "still generating" in str(err)
    assert "throughput fell" not in str(err)


def test_a_collapse_in_throughput_is_reported(monkeypatch):
    fast = [(t, _tok(400)) for t in range(1, 120)]
    trickle = [(t, _tok(1)) for t in range(120, 311, 5)]
    err = _run(monkeypatch, fast + trickle)
    assert err.stream["stalled"] is False
    assert "throughput fell" in str(err)
    assert err.stream["chars_per_min"][0] > 100 * err.stream["chars_per_min"][3]


def test_nothing_ever_arriving_stays_a_plain_timeout(monkeypatch):
    err = _run(monkeypatch, [(t, KEEPALIVE) for t in range(10, 311, 10)])
    assert err.kind == "timeout" and err.retryable


class _TDef:
    id = "t-1"
    category = "reasoning"


def _classify(stream):
    attempt = {"error_kind": "think_timeout", "tokens_out": 0, "stream": stream}
    result = {"score": {"status": "scored", "score": 0.0,
                        "summary": "run failed (all attempts errored)"},
              "status": "error", "attempts": [attempt]}
    return assess.classify(result, _TDef(), assess.load_cfg())


def test_a_stall_is_charged_to_infra_and_a_live_timeout_to_the_model():
    stalled = _classify({"stalled": True, "silent_tail_s": 812.0,
                         "last_token_s": 688.0})
    assert stalled["category"] == "stream-stall"
    assert stalled["attribution"] == "infra"
    live = _classify({"stalled": False})
    assert live["category"] == "think-timeout"
    assert live["attribution"] == "model"
    assert _classify(None)["category"] == "think-timeout"


@pytest.mark.parametrize("adapter_class", [adapters.OpenAICompatAdapter, adapters.AnthropicAdapter])
@pytest.mark.parametrize("error, retryable, kind", [
    ({"message": "request exceeds the available context size", "code": 400}, False, "api"),
    ({"message": "exceed_context_size_error: too many tokens"}, False, "api"),
    ({"message": "overloaded", "code": 503}, True, "api"),
    ({"message": "temporary provider failure"}, True, "api"),
    ({"message": "invalid key", "code": 401}, False, "auth"),
    ({"message": "slow down", "code": 429}, True, "rate_limit"),
])
def test_stream_errors_use_the_shared_retry_policy(monkeypatch, adapter_class, error, retryable, kind):
    clock = _Clock()
    monkeypatch.setattr(adapters, "now_ms", clock)
    event = "data: " + json.dumps({"type": "error", "error": error})
    monkeypatch.setattr(adapters.httpx, "stream",
                        lambda *a, **k: _Stream(clock, [(1, event)]))
    monkeypatch.setenv("TEST_STREAM_KEY", "test-only")
    model = Model(name="m", provider="mock", model="x", key_env="TEST_STREAM_KEY",
                  base_url="http://example.invalid/v1", local=True)
    with pytest.raises(AdapterError) as caught:
        adapter_class(model)._chat_stream({}, timeout_s=10)
    assert caught.value.retryable is retryable
    assert caught.value.kind == kind
