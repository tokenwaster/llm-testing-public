import ast
import json
import sys
from types import SimpleNamespace

import pytest

from harness import adapters, config, isolation, runner, scoring, tools, util


@pytest.mark.parametrize("code,tests", [
    (0, {"test_a": "passed"}),
    (1, {"test_a": "passed", "test_b": "passed"}),
    (0, {"test_a": "passed", "test_b": "failed"}),
    (3, {"test_a": "passed", "test_b": "passed"}),
    (0, {"test_a": "passed", "test_b": "unexpected"}),
])
def test_invalid_receipts_are_not_scored(code, tests):
    with pytest.raises(isolation.IsolationError):
        scoring._grade_receipt(SimpleNamespace(scoring={}), {"test_a", "test_b"},
                               {"exit": code, "tests": tests, "detail": "2 passed in 0.1s"})


def test_declared_checker_names_are_unique():
    for path in config.TASKS_DIR.glob("*/*/checker.py"):
        nodes = ast.parse(path.read_text(encoding="utf-8-sig")).body
        names = [n.name for n in nodes if isinstance(n, ast.FunctionDef)
                 and n.name.startswith("test_")]
        assert names and len(names) == len(set(names)), path


def test_grade_gate_uses_test_identity():
    task = SimpleNamespace(scoring={"automated_max": .8,
                                    "gate": {"when_failed": "playable", "cap": .2}})
    tests = {"test_playable": "failed", "test_layout": "passed"}
    r = scoring._grade_receipt(task, set(tests), {"exit": 1, "tests": tests})
    assert r["score"] == .2


def test_bounded_output():
    res = util.run_capped([sys.executable, "-I", "-c", "print('a'*50000)"],
                          timeout=10, output_limit=512)
    assert res.output_exceeded and res.returncode != 0
    assert len(res.stdout) + len(res.stderr) <= 512


@pytest.mark.parametrize("provider", ["claude-cli", "codex-cli"])
def test_cli_agent_turns_are_mediated_and_capped(tmp_path, provider):
    calls = []

    def chat(messages, system, timeout_s):
        calls.append(messages)
        return adapters.ChatResult(text=json.dumps({"calls": [
            {"name": "list_files", "args": {}}, {"name": "list_files", "args": {}}]}),
            total_ms=1)

    model = SimpleNamespace(is_cli=True, provider=provider)
    r = runner.TaskRunner(tmp_path, model, SimpleNamespace(chat=chat))
    r._log = lambda *args: None
    task = SimpleNamespace(prompt="fixture", max_turns=2, timeout_s=3, max_retries=0)
    attempts = []
    turns, _, status = r._run_agentic(task, tmp_path, tmp_path, attempts)
    assert len(calls) == len(attempts) == turns == 2
    assert status == "max_turns"
    assert "workspace is empty" in calls[1][0]["content"]
    assert not hasattr(adapters.ADAPTERS[provider], "chat_agentic")


@pytest.mark.skipif(sys.platform != "win32", reason="Windows isolation")
def test_tool_permissions(tmp_path):
    outside = tmp_path / "outside.txt"
    outside.write_text("fixture")
    ws = tmp_path / "work"
    ws.mkdir()
    (ws / "tool.py").write_text("""from pathlib import Path
import sys, os
assert "OPENROUTER_API_KEY" not in os.environ
try:
    Path(sys.argv[1]).read_text()
except PermissionError:
    Path("result.txt").write_text("access denied")
""")
    output = tools.execute_tool(ws, "run_python", {"path": "tool.py", "args":[str(outside)]})
    assert "exit code: 0" in output, output
    assert (ws / "result.txt").read_text() == "access denied"


def grade_fixture(tmp_path, source, web=False):
    checker = tmp_path / "fixture.py"
    checker.write_text(source)
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / "solution.py").write_text("def add(x, y):\n    from pathlib import Path\n    assert not Path('test_checker.py').exists()\n    return x+y\n")
    (ws / "app.html").write_text("<h1>Fixture</h1>")
    task = SimpleNamespace(checker=checker, scoring={}, checker_timeout_s=45,
                           scoring_type="webapp" if web else "pytest")
    return scoring.run_pytest_checker(task, ws)


def test_checker_separates_python_submission(tmp_path):
    result = grade_fixture(tmp_path, """from solution import add
def test_sum():
    assert add(1, 2) == 3
def test_failure():
    assert add(1, 2) == 4
""")
    assert result["score"] == .5


def test_checker_browser_is_offline(tmp_path):
    result = grade_fixture(tmp_path, """from pathlib import Path
from playwright.sync_api import sync_playwright
def test_page():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for p in (browser.new_page(), browser.new_context().new_page()):
            p.goto(Path('app.html').resolve().as_uri())
            assert p.locator('h1').inner_text() == 'Fixture'
            assert not p.evaluate('navigator.onLine')
        browser.close()
""", web=True)
    assert result["score"] == 1, result["detail"]



def test_checker_preserves_mutation_and_exceptions(tmp_path):
    checker = tmp_path / "check.py"
    checker.write_text("""import pytest
from inventory import add
def test_mutate():
    d = {}
    add(d, 3)
    assert d == {"qty": 3}
    with pytest.raises(ValueError):
        add(d, -1)
""")
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / "inventory.py").write_text("""def add(d, n):
    if n < 0: raise ValueError()
    d['qty'] = n
""")
    task = SimpleNamespace(checker=checker, scoring={}, checker_timeout_s=30, scoring_type="pytest")
    result = scoring.run_pytest_checker(task, ws)
    assert result["score"] == 1, result["detail"]


def test_checker_handles_checker_callbacks(tmp_path):
    checker = tmp_path / "check.py"
    checker.write_text("""from collkit import group
def test_callback():
    assert group([1, 2], lambda x: x % 2) == {1: [1], 0: [2]}
""")
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / "collkit.py").write_text("""def group(xs, key):
    return {key(x): [x] for x in xs}
""")
    task = SimpleNamespace(checker=checker, scoring={}, checker_timeout_s=30, scoring_type="pytest")
    result = scoring.run_pytest_checker(task, ws)
    assert result["score"] == 1, result["detail"]


def test_checker_refuses_unexpected_skips():
    with pytest.raises(isolation.IsolationError):
        scoring._grade_receipt(SimpleNamespace(scoring={}), {"test_a", "test_b"}, {
            "exit": 0, "tests": {"test_a": "passed", "test_b": "skipped"}})


def test_cli_deadline_does_not_restart_each_turn(tmp_path, monkeypatch):
    now = [0.0]
    calls = []

    def chat(messages, system, timeout_s):
        calls.append(timeout_s)
        now[0] += 2
        return adapters.ChatResult(text='{"calls":[{"name":"list_files","args":{}}]}',
                                   total_ms=2000)

    monkeypatch.setattr(runner, "time", SimpleNamespace(monotonic=lambda: now[0]))
    r = runner.TaskRunner(tmp_path, SimpleNamespace(is_cli=True), SimpleNamespace(chat=chat))
    r._log = lambda *args: None
    task = SimpleNamespace(prompt="fixture", max_turns=15, timeout_s=3, max_retries=0)
    turns, _, status = r._run_agentic(task, tmp_path, tmp_path, [])
    assert calls == [3, 1]
    assert turns == 2 and status == "error"


@pytest.mark.skipif(sys.platform != "win32", reason="Windows isolation")
def test_timeout_releases_restricted_workspace(tmp_path):
    from harness import winprocess
    with winprocess.workspace() as (work, exe, sid):
        code, _ = winprocess.run(exe, ["-c", "import time; time.sleep(5)"],
                                 work, sid, 0.1)
        assert code is None
    assert not work.exists()


def test_workspace_rejects_links_and_alternate_streams(tmp_path):
    for name in ("../outside", "child/../../outside", "/abs", "x:stream", "C:/temp"):
        with pytest.raises(ValueError):
            isolation.safe_path(tmp_path, name)


def test_checker_standalone_script(tmp_path):
    checker = tmp_path / "fixture.py"
    checker.write_text("""TOOL_TIMEOUT_S = 5
def run_tool(content: str, tmp_path):
    raise AssertionError("unmediated")

def test_file(tmp_path):
    assert run_tool("fixture", tmp_path) == ["fixture"]
""")
    ws = tmp_path / "work"
    ws.mkdir()
    (ws / "wordstats.py").write_text("import sys;print(open(sys.argv[1]).read())")
    task = SimpleNamespace(checker=checker, scoring={}, checker_timeout_s=20, scoring_type="pytest")
    result = scoring.run_pytest_checker(task, ws)
    assert result["score"] == 1, result["detail"]
