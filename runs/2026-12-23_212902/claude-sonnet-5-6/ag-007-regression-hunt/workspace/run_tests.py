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
    raise AssertionError(f"did not raise {exc.__name__}")


sys.dont_write_bytecode = True
sys.modules["pytest"] = types.SimpleNamespace(raises=raises)
tests = {k: v for k, v in runpy.run_path("tests/test_toolkit.py").items()
         if k.startswith("test_")}
failed = 0
for name, fn in tests.items():
    try:
        fn()
    except Exception:
        failed += 1
        print("FAIL", name)
        traceback.print_exc()
print(f"{len(tests) - failed} passed, {failed} failed")
