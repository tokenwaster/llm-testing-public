import json
from types import SimpleNamespace

import pytest

from harness import adapters, runner, tools


def batch(*calls):
    return json.dumps({"calls": [{"name": name, "args": args} for name, args in calls]})


WRITE = batch(("write_file", {"path": "example.py", "content": "print('ok')"}))
READ = batch(("read_file", {"path": "example.py"}))
DONE = '{"done":"finished"}'


def parse(text):
    return adapters.parse_cli_calls(text, tools.TOOL_DEFS, 3)


def test_commentary_and_fences_preserve_file_contents():
    content = 'line 1\n' + READ + '\nline 3'
    obj = batch(("write_file", {"path": "example.txt", "content": content}))
    for text in [obj, "Found two issues.\n\n" + obj + "\nNext step.", "\x60\x60\x60json\n" + obj + "\n\x60\x60\x60"]:
        call, = parse(text)
        assert (call.name, call.args["content"]) == ("write_file", content)
    assert parse("Already finished.\n" + DONE) == []


def test_batches_are_ordered_and_have_unique_ids():
    calls = parse(WRITE + "\nOutput: simulated\n" + READ + "\n" + DONE)
    assert [c.name for c in calls] == ["write_file", "read_file"]
    assert len({c.id for c in calls}) == 2


@pytest.mark.parametrize("bad", [
    '{"calls": [', '{"calls":[]}', '{"calls": [], "calls": []}', '[]',
    batch(("unknown", {})), batch(("write_file", {"path": "x"})),
    batch(("run_python", {"path": "x.py", "args": [1]})),
    batch(("read_file", {"path": "../outside"})),
    batch(("read_file", {"path": "x", "extra": 1})),
    json.dumps({"example": json.loads(READ)}),
    "\x60\x60\x60python\n" + READ + "\n\x60\x60\x60",
    DONE + "\n" + WRITE, "example: " + READ, "no commands",
    "\n".join([READ] * 33),
])
def test_invalid_or_ambiguous_replies_do_not_dispatch(bad):
    with pytest.raises(ValueError):
        parse(bad)


def agent(tmp_path, replies, limit=3):
    events = []
    prompts = []
    answers = iter(replies)

    def chat(messages, system, timeout_s):
        prompts.append(messages[0]["content"])
        return adapters.ChatResult(next(answers), total_ms=3, tokens_out=12)

    r = runner.TaskRunner(tmp_path, SimpleNamespace(is_cli=True, name="fixture"), SimpleNamespace(chat=chat))
    r._log = lambda path, event, details: events.append((event, details))
    task = SimpleNamespace(prompt="fixture", max_turns=limit, timeout_s=20,
                           max_retries=0, id="fixture")
    attempts = []
    turns, _, status = r._run_agentic(task, tmp_path, tmp_path, attempts)
    return status, turns, attempts, prompts, events


def test_malformed_second_batch_rejects_whole_turn_and_uses_existing_budget(tmp_path):
    status, turns, attempts, prompts, events = agent(tmp_path, [WRITE + '\n{"calls":[', DONE])
    assert status == "ok" and turns == 2
    assert not (tmp_path / "example.py").exists()
    assert "No actions ran" in prompts[1]
    assert attempts[0]["error_kind"] == "tool_format" and attempts[0]["tokens_out"] == 12
    assert any(event == "format_error" for event, _ in events)
    assert agent(tmp_path, ["bad", "bad"], limit=2)[:2] == ("max_turns", 2)


def test_only_real_tool_results_are_returned_to_model(tmp_path):
    reply = WRITE + "\nOutput: imaginary output\n" + READ + "\n" + DONE
    status, turns, _, prompts, events = agent(tmp_path, [reply, DONE])
    assert (status, turns) == ("ok", 2)
    assert "imaginary output" not in prompts[1]
    assert "OK: wrote" in prompts[1]
    assert [d["output"] for e, d in events if e == "tool_result"][-1] == "print('ok')"


@pytest.mark.parametrize("reply", [
    '{"calls":[{"done":"Fixed the package"}]}',
    'Verified.\n\n{"calls":[{"name":"done","args":{"summary":"Finished"}}]}',
    '{"name":"done","args":{"summary":"Finished"}}',
])
def test_completion_variants_finish_without_dispatch_or_reprompt(tmp_path, reply):
    status, turns, attempts, prompts, events = agent(tmp_path, [reply])
    assert (status, turns, len(prompts)) == ("ok", 1, 1)
    assert attempts[0]["error_kind"] is None
    assert not any(e in ("format_error", "tool_result") for e, _ in events)


def test_standalone_call_runs_once_and_returns_real_output(tmp_path):
    reply = '{"name":"list_files","args":{}}'
    status, turns, _, prompts, events = agent(tmp_path, [reply, DONE])
    assert (status, turns) == ("ok", 2)
    assert "workspace is empty" in prompts[1]
    assert [d["tool"] for e, d in events if e == "tool_result"] == ["list_files"]


def test_nested_done_cannot_suppress_real_results(tmp_path):
    obj = json.loads(WRITE)
    obj["calls"].append({"done": "finished"})
    status, turns, _, prompts, _ = agent(tmp_path, [json.dumps(obj), DONE])
    assert (status, turns) == ("ok", 2)
    assert "OK: wrote" in prompts[1]


@pytest.mark.parametrize("bad", [
    '{"calls":[{"done":true}]}',
    '{"calls":[{"done":"ok","args":{}}]}',
    '{"name":"done","args":{"summary":false}}',
    '{"name":"done","args":{"summary":"ok","extra":1}}',
    '{"calls":[{"done":"ok"},{"name":"list_files","args":{}}]}',
    '{"calls":[{"done":"ok"},{"done":"again"}]}',
    '{"name":"read_file","args":{"path":"../outside"}}',
    '{"name":"unknown","args":{}}',
    '{"name":"list_files","args":{},"id":"turn-1-0"}',
    '{"calls":[{"name":"list_files","args":{}}]',
    json.dumps(json.loads(READ)["calls"]),
    "\n".join([READ] * 32 + ['{"name":"list_files","args":{}}']),
])
def test_alternate_shapes_keep_validation_and_turn_limit(bad):
    with pytest.raises(ValueError):
        parse(bad)


def test_completion_alongside_calls_preserves_pending_actions():
    assert parse('{"calls": [], "done": "finished"}') == []
    obj = json.loads(READ)
    obj["done"] = "finished"
    assert parse(json.dumps(obj)) == parse(READ)
    for invalid in (dict(obj, done=False), dict(obj, extra=1), dict(obj, calls=None)):
        with pytest.raises(ValueError):
            parse(json.dumps(invalid))
