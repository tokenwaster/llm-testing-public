import contextlib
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


# Minimal stand-in: pytest is not installed, and the tests only use raises().
sys.modules["pytest"] = types.SimpleNamespace(raises=raises)
sys.path.insert(0, "tests")
import test_toolkit

tests = [f for n, f in vars(test_toolkit).items() if n.startswith("test_")]
failed = 0
for test in tests:
    try:
        test()
    except Exception:
        failed += 1
        print(test.__name__)
        traceback.print_exc()
print(f"{len(tests) - failed} passed, {failed} failed")
sys.exit(bool(failed))
