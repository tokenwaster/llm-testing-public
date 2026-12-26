import os
import sys
import traceback
import types
import importlib

root = os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0, root)
sys.dont_write_bytecode = True

try:
    import pytest  # noqa: F401
except ModuleNotFoundError:
    # Minimal stand-in providing pytest.raises, the only feature the tests use.
    class _Raises:
        def __init__(self, exc):
            self.exc = exc

        def __enter__(self):
            return self

        def __exit__(self, et, ev, tb):
            if et is None:
                raise AssertionError(f"DID NOT RAISE {self.exc}")
            return issubclass(et, self.exc)

    stub = types.ModuleType("pytest")
    stub.raises = _Raises
    sys.modules["pytest"] = stub

sys.path.insert(0, os.path.join(root, "tests"))
mod = importlib.import_module("test_toolkit")

passed = failed = 0
for name in sorted(dir(mod)):
    if name.startswith("test_") and callable(getattr(mod, name)):
        try:
            getattr(mod, name)()
            passed += 1
            print(f"PASS {name}")
        except Exception:
            failed += 1
            print(f"FAIL {name}")
            traceback.print_exc()

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
