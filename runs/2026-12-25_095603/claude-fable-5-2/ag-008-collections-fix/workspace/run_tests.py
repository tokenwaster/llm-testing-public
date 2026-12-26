"""Run tests/test_collkit.py.

Uses real pytest if it is installed. Otherwise falls back to a minimal
in-memory stand-in that only provides `pytest.raises`, which is the only
pytest feature the test file uses. Nothing under tests/ is modified.
"""
import contextlib
import importlib.util
import os
import sys
import traceback
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TEST_FILE = os.path.join(HERE, "tests", "test_collkit.py")

try:
    import pytest  # noqa: F401
    HAVE_PYTEST = True
except ModuleNotFoundError:
    HAVE_PYTEST = False

if HAVE_PYTEST:
    sys.exit(pytest.main(["-v", TEST_FILE]))

print("pytest not installed: using in-memory fallback runner\n")


@contextlib.contextmanager
def raises(exc_type):
    try:
        yield
    except exc_type:
        return
    raise AssertionError("DID NOT RAISE %s" % exc_type.__name__)


shim = types.ModuleType("pytest")
shim.raises = raises
sys.modules["pytest"] = shim

spec = importlib.util.spec_from_file_location("test_collkit", TEST_FILE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

tests = [(n, f) for n, f in vars(mod).items() if n.startswith("test_") and callable(f)]
passed = failed = 0
for name, fn in tests:
    try:
        fn()
    except Exception:
        failed += 1
        print("FAILED", name)
        traceback.print_exc()
    else:
        passed += 1
        print("PASSED", name)

print("\n%d passed, %d failed (of %d)" % (passed, failed, len(tests)))
sys.exit(1 if failed else 0)
