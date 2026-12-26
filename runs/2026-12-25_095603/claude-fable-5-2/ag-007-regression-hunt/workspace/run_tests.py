"""Run tests/test_toolkit.py without pytest installed.

Uses real pytest if available; otherwise injects a minimal in-memory stand-in
that provides only `pytest.raises` (all the test file uses). The test file
itself is imported unmodified.
"""
import importlib.util
import os
import sys
import traceback
import types

here = os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
sys.path.insert(0, here)
sys.dont_write_bytecode = True

try:
    import pytest  # noqa: F401
    sys.exit(pytest.main(["-q", "-p", "no:cacheprovider",
                          "tests/test_toolkit.py"]))
except ModuleNotFoundError:
    pass


class _Raises:
    def __init__(self, exc):
        self.exc = exc

    def __enter__(self):
        return self

    def __exit__(self, etype, evalue, tb):
        if etype is None:
            raise AssertionError(f"DID NOT RAISE {self.exc!r}")
        return issubclass(etype, self.exc)


shim = types.ModuleType("pytest")
shim.raises = _Raises
sys.modules["pytest"] = shim

spec = importlib.util.spec_from_file_location(
    "test_toolkit", os.path.join(here, "tests", "test_toolkit.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

tests = [(n, f) for n, f in vars(mod).items()
         if n.startswith("test_") and callable(f)]
passed = failed = 0
for name, fn in tests:
    try:
        fn()
    except Exception:
        failed += 1
        print(f"FAIL {name}")
        traceback.print_exc()
    else:
        passed += 1
        print(f"PASS {name}")

print(f"\n{passed} passed, {failed} failed, {len(tests)} collected "
      "(run via pytest.raises shim, not real pytest)")
sys.exit(1 if failed else 0)
