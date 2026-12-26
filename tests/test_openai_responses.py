import json
from types import SimpleNamespace

import httpx
import pytest

from harness import adapters, ctxfit, runner
from harness.registry import Model
from harness.util import read_json, write_json


BASE = "https://api.openai.com/v1"
CONFLICT = {"error": {"message": "On this model, function tools conflict with the default "
                      "'reasoning_effort' in Chat Completions.", "param": "reasoning_effort",
                      "type": "invalid_request_error"}}


def direct(name="gpt-6.2-sol"):
    return Model(name, "openai", name, base_url=BASE + "/", temperature=None,
                 max_tokens=65536, stream=True)


@pytest.mark.parametrize("name", ["gpt-6.2-sol", "gpt-6.3-astra"])
def test_reasoning_and_calls_round_trip_without_persisting_state(tmp_path, monkeypatch, name):
    model = direct(name)
    actor = runner.TaskRunner(tmp_path, model, adapters.OpenAICompatAdapter(model))
    output = [{"type": "reasoning", "id": "rs_1", "summary": [], "encrypted_content": "opaque-test"},
              {"type": "function_call", "id": "fc_1", "call_id": "call_a",
               "name": "list_files", "arguments": "{}"},
              {"type": "function_call", "id": "fc_2", "call_id": "call_b",
               "name": "read_file", "arguments": '{"path":"x"}'}]
    sent = []

    def post(url, *, json, **kw):
        assert url == BASE + "/responses"
        sent.append(json)
        return httpx.Response(200, json=dict(status="completed", output=output if len(sent) == 1 else [
            dict(type="message", content=[dict(type="output_text", text="done")])],
            usage=dict(input_tokens=200, output_tokens=40, input_tokens_details=dict(cached_tokens=120),
                       output_tokens_details=dict(reasoning_tokens=23))))

    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setattr(runner, "execute_tool", lambda w, n, a, deadline=None: n + a.get("path", ""))
    attempts = []
    task = SimpleNamespace(prompt="test", max_turns=2, timeout_s=10, max_retries=0)
    assert actor._run_agentic(task, tmp_path, tmp_path, attempts) == (2, "done", "ok")
    for payload in sent:
        assert payload["model"] == name and payload["max_output_tokens"] == 65536
        assert payload["instructions"] == runner.AGENT_SYSTEM_PROMPT
        assert payload["store"] is False
        assert payload["include"] == ["reasoning.encrypted_content"]
        assert not {"max_tokens", "max_completion_tokens", "reasoning_effort", "reasoning",
                    "temperature", "top_p", "messages", "previous_response_id"} & payload.keys()
        assert payload["tools"] == [dict(type="function", strict=False, **t) for t in runner.TOOL_DEFS]
    assert sent[1]["input"] == sent[0]["input"] + output + [
        dict(type="function_call_output", call_id="call_a", output="list_files"),
        dict(type="function_call_output", call_id="call_b", output="read_filex")]
    assert len(attempts) == 2
    for a in attempts:
        assert a["endpoint"] == "responses"
        assert (a["tokens_in"], a["tokens_out"], a["cache_read_tokens"], a["reasoning_tokens"]) == (200, 40, 120, 23)
    assert "opaque-test" not in (tmp_path / "transcript.jsonl").read_text(encoding="utf8")
    assert "opaque-test" not in json.dumps(attempts)


def test_incomplete_call_is_never_executed():
    r = adapters._responses_result(dict(status="incomplete", incomplete_details=dict(reason="max_output_tokens"),
        output=[dict(type="function_call", name="write_file", arguments="{")],
        usage=dict(output_tokens=65536, output_tokens_details=dict(reasoning_tokens=65530))), 1)
    assert not r.tool_calls and r.stop_reason == "length" and r.tokens_out == 65536
    assert r.reasoning_tokens == 65530


def test_malformed_arguments_do_not_become_empty_tool_calls():
    with pytest.raises(adapters.AdapterError):
        adapters._responses_result(dict(status="completed", output=[
            dict(type="function_call", call_id="c", name="list_files", arguments="{")]), 1)


@pytest.mark.parametrize("base,tools", [(BASE, None), ("https://other.invalid/v1", runner.TOOL_DEFS)])
def test_existing_chat_routes_unchanged(monkeypatch, base, tools):
    m = direct()
    m.base_url = base
    m.stream = False

    def post(url, *, json, **kw):
        assert url == base + "/chat/completions"
        assert "messages" in json and "input" not in json
        if tools:
            assert json["tools"][0]["function"]["name"] == "list_files"
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

    monkeypatch.setattr(httpx, "post", post)
    assert adapters.OpenAICompatAdapter(m).chat([], tools=tools).text == "ok"


@pytest.mark.parametrize("status,body,kind", [
    (400, CONFLICT, "tools_rejected"),
    (422, {"error": {"param": "tools[0].parameters", "message": "invalid schema"}}, "tools_rejected"),
    (400, {"error": {"message": "model does not support function calling"}}, "tools_rejected"),
    (400, {"error": {"param": "reasoning_effort", "message": "invalid effort"}}, "request_rejected"),
    (400, {"error": {"message": "maximum context length exceeded by tools"}}, "api"),
    (401, CONFLICT, "auth"), (429, CONFLICT, "rate_limit"), (500, CONFLICT, "api")])
def test_tool_rejection_is_narrow(status, body, kind):
    assert adapters._classify_http(status, json.dumps(body)).kind == kind


@pytest.mark.parametrize("status", [400, 401])
def test_mixed_queue_continues_only_for_tool_rejection(tmp_path, monkeypatch, status):
    model = direct()
    dirs = [tmp_path / str(i) for i in range(2)]
    for d in dirs:
        write_json(d / "run.json", {"models": [model.name]})
    tasks = [SimpleNamespace(id=f"t{i}", tier=2 if i < 8 else 1, prompt="x",
                             timeout_s=5, max_retries=2, max_turns=2) for i in range(26)]
    seen = []
    monkeypatch.setattr(ctxfit, "plan", lambda *a: {model.name: None})

    def post(url, **kw):
        assert url == BASE + "/responses"
        return httpx.Response(status, json=CONFLICT)

    def fake_task(self, task):
        seen.append((self.run_dir.name, task.id))
        if task.tier == 2:
            folder = self.run_dir / model.name / task.id
            folder.mkdir(parents=True)
            self._run_agentic(task, folder, folder, [])
            pytest.fail("Expected a rejection")
        return dict(status="ok", wall_ms=1, tokens_in=1, tokens_out=1, n_retries=0)

    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setattr(runner.TaskRunner, "run_task", fake_task)
    runner.run_model_cycles(dirs, model, tasks, progress=lambda _: None)
    assert seen[0] == ("0", "t0")
    if status == 401:
        assert len(seen) == 1
        assert read_json(dirs[0] / "run.json")["stopped_reason"] == "auth"
        return
    assert seen[1:] == [(d.name, t.id) for d in dirs for t in tasks[8:]]
    for d in dirs:
        manifest = read_json(d / "run.json")
        assert not manifest.get("stopped_reason")
        assert manifest["dropped_unscored"] == [
            dict(model=model.name, task=t.id, reason="tools_rejected") for t in tasks[:8]]
        assert not list(d.rglob("score.json"))


def test_explicit_effort_and_reduced_reservation(monkeypatch):
    m = direct()
    m.extra = {"reasoning_effort": "high"}
    def post(url, *, json, **kw):
        assert json["reasoning"] == {"effort": "high"}
        assert "reasoning_effort" not in json and json["max_output_tokens"] == 4000
        return httpx.Response(200, json={"status": "completed", "output": [
            dict(type="message", content=[dict(type="refusal", refusal="declined")])]})
    monkeypatch.setattr(httpx, "post", post)
    result = adapters.OpenAICompatAdapter(m).chat([], tools=runner.TOOL_DEFS, max_tokens=4000)
    assert result.text == "declined" and m.max_tokens == 65536
    assert m.extra == {"reasoning_effort": "high"}


def test_rejected_schema_in_response_body():
    with pytest.raises(adapters.AdapterError) as exc:
        adapters._responses_result(dict(status="failed", **CONFLICT), 1)
    assert exc.value.kind == "tools_rejected" and not exc.value.retryable
