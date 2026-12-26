import sys
import types
import importlib.util
import traceback

# Minimal pytest shim (pytest is not installed in this environment).
pytest_stub = types.ModuleType("pytest")


class _Raises:
    def __init__(self, exc):
        self.exc = exc

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            raise AssertionError("DID NOT RAISE %r" % (self.exc,))
        return issubclass(exc_type, self.exc)


pytest_stub.raises = lambda exc: _Raises(exc)
sys.modules.setdefault("pytest", pytest_stub)

spec = importlib.util.spec_from_file_location("test_collkit", "tests/test_collkit.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

names = sorted(n for n in vars(mod) if n.startswith("test_"))
passed = failed = 0
for name in names:
    try:
        getattr(mod, name)()
    except Exception:
        failed += 1
        print("FAIL", name)
        traceback.print_exc()
    else:
        passed += 1
        print("PASS", name)
print("%d passed, %d failed (%d tests)" % (passed, failed, len(names)))
raise SystemExit(1 if failed else 0)
