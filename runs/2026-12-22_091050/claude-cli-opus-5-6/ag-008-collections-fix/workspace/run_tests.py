import contextlib
import os
import runpy
import sys
import traceback
import types

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

try:
    import pytest  # noqa: F401
except ModuleNotFoundError:
    # Minimal stand-in: the suite only uses pytest.raises.
    @contextlib.contextmanager
    def raises(exc):
        try:
            yield
        except exc:
            return
        raise AssertionError("did not raise %s" % exc.__name__)

    stub = types.ModuleType("pytest")
    stub.raises = raises
    sys.modules["pytest"] = stub

ns = runpy.run_path(os.path.join(ROOT, "tests", "test_collkit.py"))
passed = failed = 0
for name, fn in list(ns.items()):
    if name.startswith("test_") and callable(fn):
        try:
            fn()
            passed += 1
            print("PASS", name)
        except Exception:
            failed += 1
            print("FAIL", name)
            traceback.print_exc()
print("%d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)
