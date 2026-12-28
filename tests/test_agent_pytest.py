import sys
from pathlib import Path

import pytest

from harness import adapters, tools


def test_pytest_cli_schema_and_paths(tmp_path):
    for args in ('{}', '{"path":"."}', '{"path":"tests/test_one.py"}'):
        text = '{"calls":[{"name":"run_pytest","args":' + args + '}]}'
        assert adapters.parse_cli_calls(text, tools.TOOL_DEFS, 1)[0].name == "run_pytest"
    for args in ({"path": "../outside.py"}, {"path": "-p"}, {"args": ["--version"]},
                 {"path": "C:/outside.py"}):
        assert tools.execute_tool(tmp_path, "run_pytest", args).startswith("ERROR:")
    assert "deadline expired" in tools.execute_tool(tmp_path, "run_pytest", {}, deadline=0)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows AppContainer")
@pytest.mark.parametrize("name,expected", [
    ("ag-007-regression-hunt", "3 failed, 12 passed"),
    ("ag-008-collections-fix", "3 failed, 7 passed"),
])
def test_supplied_suites_collect_all_tests(name, expected):
    root = Path(__file__).resolve().parents[1] / "tasks" / "agentic" / name / "setup"
    result = tools.execute_tool(root, "run_pytest", {"path": "tests"})
    assert result.startswith("exit code: 1") and expected in result, result


@pytest.mark.skipif(sys.platform != "win32", reason="Windows AppContainer")
def test_nested_script_and_restricted_pytest(tmp_path):
    tests = tmp_path / "tests"
    tests.mkdir()
    (tmp_path / "example.py").write_text("answer = 42")
    (tests / "helper.py").write_text("value = 42")
    (tests / "probe.py").write_text(
        "import pytest, helper, example, sys\n"
        "assert helper.value == example.answer and sys.argv[1:] == ['ok']\n"
        "print('imports ready')\n")
    out = tools.execute_tool(tmp_path, "run_python", {"path": "tests/probe.py", "args": ["ok"]})
    assert "exit code: 0" in out and "imports ready" in out, out
    (tmp_path / "conftest.py").write_text("raise RuntimeError('unexpected plugin')")
    (tmp_path / "pytest.ini").write_text("[pytest]\naddopts = --invalid\n")
    (tests / "test_example.py").write_text(
        "import pytest, example, os, pathlib\n"
        "def test_good():\n"
        "    assert 'OPENAI_API_KEY' not in os.environ\n"
        "    with pytest.raises(ValueError): int('bad')\n"
        "    pathlib.Path('temporary').touch()\n"
        "def test_bad(): assert example.answer == 41\n")
    out = tools.execute_tool(tmp_path, "run_pytest", {})
    assert "exit code: 1" in out and "1 failed, 1 passed" in out and "test_bad" in out, out
    assert not (tmp_path / "temporary").exists()
    (tmp_path / "example.py").write_text("answer = 41")
    out = tools.execute_tool(tmp_path, "run_pytest", {"path": "tests/test_example.py"})
    assert "exit code: 0" in out and "2 passed" in out, out
    out = tools.execute_tool(tmp_path, "run_pytest", {"path": "example.py"})
    assert "exit code: 5" in out and "no tests ran" in out, out
