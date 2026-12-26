"""Runs tests/test_toolkit.py without pytest installed (stubs pytest.raises)."""
import contextlib
import os
import runpy
import sys
import traceback
import types

root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, root)


@contextlib.contextmanager
def raises(exc):
    try:
        yield
    except exc:
        return
    raise AssertionError(f"did not raise {exc}")


stub = types.ModuleType("pytest")
stub.raises = raises
sys.modules["pytest"] = stub

ns = runpy.run_path(os.path.join(root, "tests", "test_toolkit.py"))
tests = {k: v for k, v in ns.items() if k.startswith("test_")}
failed = 0
for name, fn in tests.items():
    try:
        fn()
    except Exception:
        failed += 1
        print("FAIL", name)
        traceback.print_exc()
print(f"{len(tests) - failed} passed, {failed} failed")
sys.exit(bool(failed))
