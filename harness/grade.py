"""Run the trusted pytest controller in a fresh interpreter."""
import ast
import contextlib
import functools
import json
import os
from pathlib import Path
import sys
import types

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from harness import isolation

MODULES = {"solution", "inventory", "toolkit", "collkit", "textstats", "perf"}


def offline_browser():
    from playwright.sync_api import Browser
    for method in ("new_page", "new_context"):
        original = getattr(Browser, method)

        def offline(browser, *args, _open=original, **kw):
            kw.update(offline=True, service_workers="block")
            return _open(browser, *args, **kw)

        setattr(Browser, method, offline)


class Calls:
    """Expose only functions imported by the trusted checker, via a literal-only pipe."""

    def __init__(self, root, stack):
        self.root = root
        self.stack = stack
        self.pipe = None
        self.session = None

    def restricted(self):
        if self.session is None:
            self.session = self.stack.enter_context(isolation.sandbox(self.root))
        return self.session

    def call(self, module, name, *args, **kwargs):
        if self.pipe is None:
            from harness import winprocess
            work, exe, sid = self.restricted()
            code = Path(__file__).with_name("submission.py").read_text(encoding="utf-8")
            self.pipe = self.stack.enter_context(winprocess.process(exe, ["-c", code], work, sid))
        reader, writer, _ = self.pipe
        values = list(args)
        callbacks = []
        for pos, value in enumerate(values):
            if callable(value):
                callbacks.append((pos, [(x, value(x)) for x in args[0]]))
                values[pos] = None
        writer.write((ascii((module, name, values, kwargs, callbacks)) + "\n").encode())
        line = reader.readline(1024 * 1024).decode("utf-8")
        if not line.endswith("\n"):
            raise AssertionError("submission exited or returned an oversized result")
        kind, value, detail = ast.literal_eval(line)
        if kind == "error":
            cls = {"KeyError": KeyError, "ValueError": ValueError}.get(value, AssertionError)
            raise cls(detail)
        if kind != "ok":
            raise AssertionError("invalid submission response")
        if module == "inventory":
            args[0].clear()
            args[0].update(detail)
        return value

    def install(self, source):
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.ImportFrom) and node.module in MODULES:
                proxy = types.ModuleType(node.module)
                for obj in node.names:
                    setattr(proxy, obj.name, functools.partial(self.call, node.module, obj.name))
                sys.modules[node.module] = proxy


class Outcomes:
    def __init__(self):
        self.results = {}
        self.errors = []

    def pytest_runtest_logreport(self, report):
        name = report.nodeid.split("::")[-1]
        if report.when == "call" and name in self.results:
            self.errors.append(f"Duplicate outcome for {name}")
        if report.failed or report.skipped or report.when == "call":
            self.results[name] = report.outcome

    def pytest_collectreport(self, report):
        if report.failed:
            self.errors.append(str(report.longrepr)[-1500:])


def run_child(calls, args, timeout):
    from harness import winprocess
    work, exe, sid = calls.restricted()
    return winprocess.run(exe, args, work, sid, timeout)


def adapt_children(calls, source):
    if "def run_tool(content:" in source:
        start = source.index("def run_tool(content:")
        end = source.index("def test_", start)
        source = source[:start] + """def run_tool(content, tmp_path):
    work, _, _ = restricted_workspace()
    sample = work / "sample.txt"
    sample.write_text(content, encoding="utf-8")
    rc, output = restricted_run([str(work / "wordstats.py"), str(sample)], TOOL_TIMEOUT_S)
    assert rc == 0, output
    return [line.rstrip() for line in output.strip().splitlines()]


""" + source[end:]
    if "def _run_capped(code:" in source:
        start = source.index("def _run_capped(code:")
        end = source.index("def _budgeted(", start)
        source = source[:start] + """def _run_capped(code, timeout):
    rc, output = restricted_run(["-c", code], timeout)
    return rc, output, output


""" + source[end:]
        source = source.replace("\nsys.path.insert(0, str(WS))\n", "\n")
        source = source.replace("WS = Path(__file__).parent", "WS = restricted_workspace()[0]")
    return source


def main():
    if sys.platform == "win32":
        from harness.winprocess import limit_checker
        guard = limit_checker()
    import pytest
    checker, receipt, kind = sys.argv[1:]
    checker = Path(checker)
    if kind == "webapp":
        offline_browser()
    with contextlib.ExitStack() as stack:
        calls = Calls(checker.parent, stack)
        source = checker.read_text(encoding="utf-8-sig")
        calls.install(source)
        if kind == "pytest" and any(isinstance(n, ast.ImportFrom) and n.module in MODULES
                                    for n in ast.walk(ast.parse(source))):
            calls.restricted()
        if kind == "pytest" and ("def run_tool(content:" in source or "def _run_capped(code:" in source):
            bridge = types.ModuleType("_suite_children")
            bridge.restricted_workspace = calls.restricted
            bridge.restricted_run = functools.partial(run_child, calls)
            sys.modules[bridge.__name__] = bridge
            checker.write_text("from _suite_children import restricted_run, restricted_workspace\n"
                               + adapt_children(calls, source), encoding="utf-8")
        outcomes = Outcomes()
        status = pytest.main([str(checker), "-q", "--tb=line", "--color=no", "--noconftest",
                              "--import-mode=importlib", "-p", "no:cacheprovider",
                              "-c", "_harness_pytest.ini", "--rootdir", "."], plugins=[outcomes])
        if sys.platform == "win32":
            guard.finish()
        Path(receipt).write_text(json.dumps({"exit": int(status), "tests": outcomes.results,
                                             "collection": outcomes.errors}), encoding="utf-8")
        return int(status)


if __name__ == "__main__":
    raise SystemExit(main())
