import sys, os, types, traceback, inspect, contextlib

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

# --- minimal pytest stub if real pytest is unavailable -------------------
try:
    import pytest  # noqa
except ImportError:
    pytest = types.ModuleType("pytest")

    @contextlib.contextmanager
    def _raises(exc):
        try:
            yield
        except exc:
            return
        raise AssertionError(f"did not raise {exc!r}")

    pytest.raises = _raises
    sys.modules["pytest"] = pytest

# --- run the real test suite -------------------------------------------
import test_collkit as t

passed, failed = 0, []
for name, fn in sorted(vars(t).items()):
    if name.startswith("test_") and inspect.isfunction(fn):
        try:
            fn()
            passed += 1
            print(f"PASS {name}")
        except Exception:
            failed.append(name)
            print(f"FAIL {name}")
            traceback.print_exc()

print(f"\n{passed} passed, {len(failed)} failed")
if failed:
    print("failed:", failed)
    sys.exit(1)
