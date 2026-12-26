"""Runs tests/test_collkit.py without pytest (stubs only pytest.raises)."""
import contextlib
import runpy
import sys
import traceback
import types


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

ns = runpy.run_path("tests/test_collkit.py")
tests = [(k, v) for k, v in ns.items() if k.startswith("test_")]
failed = 0
for name, fn in tests:
    try:
        fn()
        print("PASS", name)
    except Exception:
        failed += 1
        print("FAIL", name)
        traceback.print_exc()
print(f"{len(tests) - failed} passed, {failed} failed")
sys.exit(bool(failed))
