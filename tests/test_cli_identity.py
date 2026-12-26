import io
import json
import subprocess
from types import SimpleNamespace

import pytest

from harness import adapters as a, runner, report
from harness.registry import Model
from harness.util import read_json, write_json


def cli(name):
    model = Model(name=name, provider=name + "-cli", model="claude-opus-5" if name == "claude" else "gpt-6-sol",
                  supports_tools=False, temperature=None)
    return a.make_adapter(model)


def stream(monkeypatch, events):
    commands = []

    def fake(cmd, **kwargs):
        commands.append(cmd)
        return SimpleNamespace(stdin=io.StringIO(), stdout=io.StringIO(
            "".join(json.dumps(e) + "\n" for e in events)), wait=lambda **kw: 0)
    monkeypatch.setattr(subprocess, "Popen", fake)
    monkeypatch.setattr(a, "_terminate_tree", lambda p: None)
    monkeypatch.setattr(a, "_codex_exe", lambda: "codex")
    monkeypatch.setattr("shutil.which", lambda name: name)
    return commands


@pytest.mark.parametrize("name,event", [
    ("claude", {"type": "assistant", "message": {"model": "claude-opus-5-5"}}),
    ("claude", {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Agent"}]}}),
    ("claude", {"type": "assistant", "parent_tool_use_id": "child"}),
    ("claude", {"type": "result", "modelUsage": {"claude-haiku-5-5": {}}, "result": "4"}),
    ("codex", {"type": "item.started", "item": {"type": "collab_tool_call", "tool": "spawn_agent"}}),
    ("codex", {"type": "item.completed", "item": {"type": "collab_agent_tool_call"}}),
    ("codex", {"type": "turn.completed", "model": "gpt-6-luna"}),
    ("codex", {"type": "model.rerouted", "to_model": "gpt-6-luna"}),
])
def test_block_before_answer_or_tool_dispatch(monkeypatch, name, event):
    commands = stream(monkeypatch, [event])
    with pytest.raises(a.AdapterError) as failure:
        a.cli_tool_turn(cli(name), [], "", [{"name": "read"}], 5)
    assert failure.value.kind == "cli_identity" and not failure.value.retryable
    assert failure.value.identity["status"] == "rejected"
    assert len(commands) == 1


def test_codex_configuration_is_not_response_evidence(monkeypatch):
    commands = stream(monkeypatch, [
        {"type": "thread.started", "model": "gpt-6-sol"},
        {"type": "item.completed", "item": {"type": "agent_message", "text": "spawn_agent"}},
        {"type": "turn.completed", "usage": {"output_tokens": 4}}])
    result = cli("codex").chat([])
    assert result.identity["status"] == "unverified" and result.served_by is None
    assert {"--no-subagents", "multi_agent", "multi_agent_v2"} <= set(commands[0])


def test_claude_mixed_usage_is_visible(monkeypatch):
    commands = stream(monkeypatch, [
        {"type": "assistant", "message": {"model": "claude-opus-5-20260901"}},
        {"type": "result", "result": "hi", "modelUsage": {
            "claude-opus-5": {"outputTokens": 90}, "claude-haiku-5-5": {"outputTokens": 3}}}])
    result = cli("claude").chat([])
    assert result.identity["status"] == "mixed usage"
    assert result.identity["model_usage"]["claude-haiku-5-5"]["outputTokens"] == 3
    assert result.served_by == "claude-opus-5-20260901"
    assert "claude-haiku-5-5" in report._identity_label({"identity": result.identity})
    assert "--safe-mode" in commands[0] and "--fallback-model" not in commands[0]


@pytest.mark.parametrize("name", ["codex", "claude"])
def test_mismatch_stops_only_affected_model_and_preserves_evidence(tmp_path, monkeypatch, name):
    adapter = cli(name)
    replies = iter([adapter.model.model, "other-model"])
    def chat(*args, **kwargs):
        return adapter._parse_result({"model": next(replies), "result": "ANSWER: 4",
                                      "_texts": ["ANSWER: 4"], "usage": {}}, 1)
    monkeypatch.setattr(adapter, "chat", chat)
    monkeypatch.setattr(runner, "make_adapter", lambda m: adapter)
    tasks = [SimpleNamespace(id=tid, tier=1, category="reasoning", content_hash="hash",
                             max_retries=1, timeout_s=5, setup_dir=None, scoring_type="answer",
                             scoring={"answer": "4", "match": "exact"}, prompt="2+2?", max_turns=1)
             for tid in ("good", "bad", "later")]
    write_json(tmp_path / "run.json", {"models": [name], "run_id": "fixture"})
    runner.run_model(tmp_path, adapter.model, tasks, manage_memory=False)
    base = tmp_path / name
    assert read_json(base / "good/score.json")["score"] == 1
    assert read_json(base / "good/metrics.json")["attempts"][0]["identity"]["status"] == "matched"
    assert not (base / "bad/score.json").exists() and not (base / "later").exists()
    event = json.loads((base / "bad/transcript.jsonl").read_bytes().splitlines()[-1])
    assert event["identity"]["models"] == ["other-model"]
    assert read_json(tmp_path / "run.json")["stopped_reason"] == "cli_identity"


def test_codex_structured_response_match(monkeypatch):
    stream(monkeypatch, [
        {"type": "item.completed", "item": {"type": "agent_message", "text": "hi", "model": "gpt-6-sol"}},
        {"type": "turn.completed", "usage": {"output_tokens": 1}}])
    result = cli("codex").chat([])
    assert result.identity["status"] == "matched" and result.served_by == "gpt-6-sol"


def test_native_delegation_in_nested_stream(monkeypatch):
    stream(monkeypatch, [{"type": "stream_event", "event": {
        "type": "content_block_start", "content_block": {"type": "tool_use", "name": "Task"}}}])
    with pytest.raises(a.AdapterError) as exc:
        cli("claude").chat([])
    assert exc.value.identity["delegation"] == "Task"


def test_child_environment_preserves_effort_without_model_overrides(monkeypatch):
    monkeypatch.setenv("CLAUDE_CODE_SUBAGENT_MODEL", "other")
    monkeypatch.setenv("CLAUDE_EFFORT_LEVEL", "high")
    env = a._cli_env()
    assert "CLAUDE_CODE_SUBAGENT_MODEL" not in env
    assert env["CLAUDE_EFFORT_LEVEL"] == "high"


@pytest.mark.parametrize("name", ["claude", "codex"])
def test_unsupported_safeguard_does_not_create_a_retryable_failure(monkeypatch, name):
    commands = stream(monkeypatch, [])
    def fake(cmd, **kwargs):
        commands.append(cmd)
        return SimpleNamespace(stdin=io.StringIO(), stdout=io.StringIO("error: unknown option"),
                               wait=lambda **kw: 0)
    monkeypatch.setattr(subprocess, "Popen", fake)
    with pytest.raises(a.AdapterError) as exc:
        cli(name).chat([])
    assert exc.value.kind == "infra" and not exc.value.retryable
    assert len(commands) == 1
