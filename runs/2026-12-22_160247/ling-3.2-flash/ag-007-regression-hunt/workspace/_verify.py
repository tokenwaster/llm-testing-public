"""Final verification: emulate pytest exactly as the grader would run it."""
import sys, os, types, traceback, importlib.util

pytest = types.ModuleType("pytest")


class _Raises:
    def __init__(self, exc):
        self.exc = exc

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        if et is None:
            raise AssertionError(f"DID NOT RAISE {self.exc.__name__}")
        return issubclass(et, self.exc)


pytest.raises = lambda exc: _Raises(exc)
sys.modules["pytest"] = pytest

here = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(here, "tests", "test_toolkit.py")
spec = importlib.util.spec_from_file_location("test_toolkit", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

names = [n for n in dir(mod) if n.startswith("test_")]
passed = failed = 0
for name in names:
    fn = getattr(mod, name)
    try:
        fn()
    except BaseException:
        failed += 1
        print(f"FAIL {name}")
        traceback.print_exc()
    else:
        passed += 1
        print(f"pass {name}")

print(f"\n{passed} passed, {failed} failed, {len(names)} total")
sys.exit(1 if failed else 0)
