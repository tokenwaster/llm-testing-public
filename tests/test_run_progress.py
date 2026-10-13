from types import SimpleNamespace

from harness.adapters import AdapterError, ChatResult
from harness.registry import Model
from harness.runner import TaskRunner, _attempt_note


class _Flaky:
    task_category = ""

    def __init__(self, failures):
        self.failures = list(failures)

    def chat(self, messages, system=None, tools=None, timeout_s=180):
        if self.failures:
            raise self.failures.pop(0)
        return ChatResult(text="ANSWER: 1", total_ms=1200.0, tokens_in=10,
                          tokens_out=5, stop_reason="stop")


def _task(retries=2):
    return SimpleNamespace(id="t-1", max_retries=retries, timeout_s=60)


def _runner(tmp_path, failures):
    m = Model(name="m", provider="openai", model="x", base_url="http://x",
              max_tokens=65536)
    r = TaskRunner(tmp_path, m, _Flaky(failures))
    said = []
    r.progress = said.append
    return r, said


def test_a_retry_is_announced_with_the_failure_and_what_comes_next(tmp_path, monkeypatch):
    monkeypatch.setattr("harness.runner.time.sleep", lambda s: None)
    r, said = _runner(tmp_path, [AdapterError("timeout after 60s: timed out",
                                              kind="timeout", retryable=True)])
    res = r._chat_with_retries(tmp_path, _task(), [{"role": "user", "content": "q"}],
                               "", None, [])
    assert res is not None and len(said) == 1
    assert "t-1: attempt 1 failed [timeout]" in said[0]
    assert "-> retrying (attempt 2 of 3)" in said[0]


def test_a_final_failure_says_it_is_giving_up(tmp_path, monkeypatch):
    monkeypatch.setattr("harness.runner.time.sleep", lambda s: None)
    errs = [AdapterError("boom", kind="api", retryable=True) for _ in range(2)]
    r, said = _runner(tmp_path, errs)
    assert r._chat_with_retries(tmp_path, _task(retries=1),
                                [{"role": "user", "content": "q"}], "", None, []) is None
    assert said[0].endswith("-> retrying (attempt 2 of 2)")
    assert said[1].endswith("-> giving up")


def test_a_non_retryable_failure_says_so(tmp_path):
    r, said = _runner(tmp_path, [AdapterError("repetition loop", kind="repetition_loop",
                                              retryable=False)])
    r._chat_with_retries(tmp_path, _task(), [{"role": "user", "content": "q"}],
                         "", None, [])
    assert "not retryable, giving up" in said[0]


def test_note_includes_time_and_tokens_when_known():
    s = _attempt_note(_task(), 1, {"error_kind": "runaway", "total_ms": 412_000,
                                   "tokens_out": 65_536,
                                   "error": "no python code block in response"},
                      "retrying")
    assert "after 412s, 65,536 tokens out - no python code block" in s
