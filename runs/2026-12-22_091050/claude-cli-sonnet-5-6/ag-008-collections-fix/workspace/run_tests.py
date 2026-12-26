import contextlib
import sys
import types


@contextlib.contextmanager
def raises(exc):
    try:
        yield
    except exc:
        return
    raise AssertionError(f"did not raise {exc.__name__}")


# pytest is not installed; the tests only use pytest.raises
sys.modules["pytest"] = types.SimpleNamespace(raises=raises)
sys.path[:0] = [".", "tests"]
import test_collkit

tests = [f for n, f in vars(test_collkit).items() if n.startswith("test_")]
failed = 0
for test in tests:
    try:
        test()
    except Exception as e:
        failed += 1
        print("FAIL", test.__name__, repr(e))
print(f"{len(tests) - failed} passed, {failed} failed")
sys.exit(1 if failed else 0)
