
import pytest

from harness import runner
from harness.adapters import AdapterError, _classify_http, _retry_after_s



def test_429_is_its_own_kind_and_retryable():
    e = _classify_http(429, '{"error":{"code":429}}', {})
    assert e.kind == "rate_limit", "a 429 must be distinguishable from a 5xx blip"
    assert e.retryable is True


def test_credit_hold_recovers_without_dropping_the_model(tmp_path, monkeypatch):
    from harness.adapters import ChatResult, _classify_stream_error
    error = _classify_http(402, '{"error":{"metadata":{"reason":"in_flight_budget_exhausted"}}}',
                           {"Retry-After": "7"})
    assert error.retryable and error.kind == "rate_limit"
    truncated = '{"error":{"message":"This request would exceed your available credits given your current in-flight requests.'
    assert _classify_http(402, truncated).kind == "rate_limit"
    assert _classify_stream_error({"code": 402, "metadata": {
        "reason": "in_flight_budget_exhausted"}}).kind == "rate_limit"
    assert not _classify_http(402, '{"error":{"message":"insufficient credits"}}').retryable
    attempts, waits = [], []

    class Hold:
        def chat(self, *args, **kwargs):
            if not attempts:
                raise error
            return ChatResult(text="ok", total_ms=1)

    actor = _runner(tmp_path, Hold(), monkeypatch)
    monkeypatch.setattr(runner.time, "sleep", waits.append)
    assert actor._chat_with_retries(tmp_path, _task(), [], "", None, attempts).text == "ok"
    assert waits == [7] and len(attempts) == 2


def test_persistent_credit_hold_is_bounded_and_unscored(tmp_path, monkeypatch):
    class Hold:
        def chat(self, *args, **kwargs):
            raise _classify_http(402, '{"error":{"message":"This request would exceed your '
                                 'available credits given your current in-flight requests."}}')

    attempts = []
    actor = _runner(tmp_path, Hold(), monkeypatch)
    with pytest.raises(runner.RateLimited):
        actor._chat_with_retries(tmp_path, _task(), [], "", None, attempts)
    assert len(attempts) == 2 and not (tmp_path / "score.json").exists()


def test_5xx_and_auth_are_unchanged():
    assert _classify_http(503, "boom", {}).kind == "api"
    assert _classify_http(500, "boom", {}).retryable is True
    assert _classify_http(401, "nope", {}).kind == "auth"
    assert _classify_http(401, "nope", {}).retryable is False


def test_retry_after_header_is_honoured():
    assert _retry_after_s({"retry-after": "30"}, "") == 30.0
    assert _retry_after_s({}, "no hint") is None
    assert _retry_after_s({}, '{"reset":1000000000}') is None


def test_real_openrouter_429_body():
    body = ('{"error":{"message":"Provider returned error","code":429,"metadata":'
            '{"raw":"moonshotai/kimi-k3 is temporarily rate-limited upstream. '
            'Please retry shortly, or add your own key","provider_name":'
            '"Moonshot AI","is_byok":false}}}')
    e = _classify_http(429, body, {"retry-after": "20"})
    assert e.kind == "rate_limit"
    assert e.retry_after == 20.0



class _Throttled:
    def __init__(self, retry_after=None):
        self.calls = 0
        self.retry_after = retry_after

    def chat(self, *a, **k):
        self.calls += 1
        raise AdapterError("HTTP 429: rate-limited upstream", kind="rate_limit",
                           retryable=True, retry_after=self.retry_after)


class _Broken:
    def chat(self, *a, **k):
        raise AdapterError("HTTP 500: boom", kind="api", retryable=True)


def _runner(tmp_path, adapter, monkeypatch):
    monkeypatch.setattr(runner.time, "sleep", lambda s: None)
    from harness.registry import Model
    m = Model(name="m", provider="openai", model="x", local=False)
    return runner.TaskRunner(tmp_path, m, adapter)


def _task():
    from harness.tasks import Task
    return Task(id="t", category="c", tier=1, title="t", path=None, prompt="p",
                scoring={"type": "answer"}, timeout_s=5, max_retries=1,
                max_turns=1, checker_timeout_s=5, content_hash="h")


def test_exhausted_retries_on_429_raise_rather_than_score_zero(tmp_path, monkeypatch):
    r = _runner(tmp_path, _Throttled(), monkeypatch)
    attempts = []
    with pytest.raises(runner.RateLimited):
        r._chat_with_retries(tmp_path, _task(), [{"role": "user", "content": "x"}],
                             "sys", None, attempts, None)
    assert len(attempts) >= 2, "should have used its retries before unwinding"


def test_a_plain_5xx_still_fails_normally(tmp_path, monkeypatch):
    r = _runner(tmp_path, _Broken(), monkeypatch)
    attempts = []
    out = r._chat_with_retries(tmp_path, _task(), [{"role": "user", "content": "x"}],
                               "sys", None, attempts, None)
    assert out is None, "a 5xx must still return None (scored as an error)"


def test_429_waits_what_the_provider_asked(tmp_path, monkeypatch):
    r = _runner(tmp_path, _Throttled(retry_after=25.0), monkeypatch)
    waits = []
    monkeypatch.setattr(runner.time, "sleep", lambda s: waits.append(s))
    with pytest.raises(runner.RateLimited):
        r._chat_with_retries(tmp_path, _task(), [{"role": "user", "content": "x"}],
                             "sys", None, [], None)
    assert waits and all(w == 25.0 for w in waits), \
        f"must honour Retry-After, not the old 2s ramp; got {waits}"


def test_429_without_a_hint_backs_off_properly(tmp_path, monkeypatch):
    r = _runner(tmp_path, _Throttled(), monkeypatch)
    waits = []
    monkeypatch.setattr(runner.time, "sleep", lambda s: waits.append(s))
    with pytest.raises(runner.RateLimited):
        r._chat_with_retries(tmp_path, _task(), [{"role": "user", "content": "x"}],
                             "sys", None, [], None)
    assert waits and waits[0] >= 10, \
        f"the old 2**n burned the whole budget in ~6s; got {waits}"


def test_streak_threshold_exists():
    assert isinstance(runner.RATE_LIMIT_STREAK, int) and runner.RATE_LIMIT_STREAK >= 1



def test_bad_parameter_is_refused_not_a_model_failure():
    e = _classify_http(
        400, '{"error":{"message":"invalid temperature: only 1 is allowed"}}')
    assert e.kind == "request_rejected"
    assert e.retryable is False


def test_unknown_model_id_is_refused():
    assert _classify_http(404, "model not found").kind == "request_rejected"


def test_context_overflow_is_NOT_a_refused_request():
    body = ('{"error":{"code":400,"message":"request (182967 tokens) exceeds '
            'the available context size (32768 tokens)",'
            '"type":"exceed_context_size_error"}}')
    e = _classify_http(400, body)
    assert e.kind == "api", \
        "a context overflow is a known limit, not a refused config"
    assert e.retryable is False


def test_refused_kinds_are_exactly_the_drop_unscored_set():
    assert _classify_http(400, "bad body").kind == "request_rejected"
    assert _classify_http(401, "nope").kind == "auth"
    assert _classify_http(429, "slow").kind == "rate_limit"
    assert _classify_http(500, "boom").kind == "api"



def test_timeout_always_retries(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from harness import runner as R
    from harness.adapters import AdapterError

    class _Timeouts:
        def __init__(self): self.calls = 0
        def chat(self, *a, **k):
            self.calls += 1
            raise AdapterError("exceeded the 10s budget", kind="timeout",
                               retryable=True)

    monkeypatch.setattr(R, "measured_window_need", lambda m, t: None)
    R.time.sleep = lambda *_: None
    r = R.TaskRunner.__new__(R.TaskRunner)
    r.run_dir, r.cancel = tmp_path, None
    r.model = SimpleNamespace(name="m")
    r.adapter = _Timeouts()
    task = SimpleNamespace(id="never-probed", max_retries=1, timeout_s=10)
    assert r._chat_with_retries(tmp_path, task, [], "", None, []) is None
    assert r.adapter.calls == 2, "an unprobed timeout must still get its retry"

@pytest.mark.parametrize("stream", [False, True])
def test_reservation_retry_is_local_to_the_rejected_turn(tmp_path, monkeypatch, stream):
    import httpx
    from harness.adapters import OpenAICompatAdapter
    from harness.registry import Model

    model = Model(name="gpt-oss-120b", provider="openai", model="openai/gpt-oss-120b",
                  base_url="https://openrouter.ai/api/v1", stream=stream,
                  temperature=None, max_tokens=65536)
    actor = runner.TaskRunner(tmp_path, model, OpenAICompatAdapter(model))
    sent = []

    def reply(method, url, **kwargs):
        import json
        sent.append(kwargs["json"])
        request = httpx.Request(method, url)
        if len(sent) == 1:
            return httpx.Response(400, request=request, json={"error": {"message":
                "This endpoint's maximum context length is 131072 tokens. However, "
                "you requested about 195349 tokens (129813 of text input, 65536 in the output)."}})
        data = {"choices": [{"delta" if stream else "message": {"content": "ANSWER: 1"},
                             "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 129813, "completion_tokens": 4}}
        return httpx.Response(200, request=request, text="data: " + json.dumps(data)
                              if stream else json.dumps(data))

    from contextlib import nullcontext
    monkeypatch.setattr(httpx, "post", lambda url, **kw: reply("POST", url, **kw))
    monkeypatch.setattr(httpx, "stream", lambda *a, **kw: nullcontext(reply(*a, **kw)))
    attempts = []
    for _ in range(2):
        result = actor._chat_with_retries(tmp_path, _task(), [{"role": "user", "content": "x"}],
                                          "sys", None, attempts)
        assert result and result.text == "ANSWER: 1"
    assert [p["max_tokens"] for p in sent] == [65536, 1259, 65536]
    assert sent[0]["messages"] == sent[1]["messages"]
    assert len(attempts) == 3 and attempts[1]["max_tokens_used"] == 1259
    assert model.max_tokens == 65536


def test_no_reservation_retry_without_a_proven_smaller_positive_budget():
    from harness.adapters import OpenAICompatAdapter
    from harness.registry import Model

    model = Model(name="m", provider="openai", model="x", max_tokens=65536)
    adapter = OpenAICompatAdapter(model)
    for prompt, output, total in [(131072, 65536, 196608), (150000, 65536, 215536),
                                  (1000, 65536, 66536), (129813, 65536, 200000),
                                  (129813, 32768, 162581)]:
        msg = ("HTTP 400: maximum context length is 131072 tokens. However, "
               f"you requested about {total} tokens ({prompt} of text input, {output} in the output)")
        assert adapter.reservation_retry(msg) is None
    assert adapter.reservation_retry("HTTP 400: too many tokens") is None
