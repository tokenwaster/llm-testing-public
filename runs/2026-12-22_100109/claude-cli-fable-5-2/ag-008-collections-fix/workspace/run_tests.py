import contextlib
import importlib.util
import os
import sys
import traceback
import types

root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, root)

try:
    import pytest  # noqa: F401
except ModuleNotFoundError:
    # Minimal stand-in for the only pytest feature the suite uses.
    stub = types.ModuleType("pytest")

    @contextlib.contextmanager
    def raises(exc):
        try:
            yield
        except exc:
            return
        raise AssertionError("DID NOT RAISE %r" % (exc,))

    stub.raises = raises
    sys.modules["pytest"] = stub

spec = importlib.util.spec_from_file_location(
    "test_collkit", os.path.join(root, "tests", "test_collkit.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

passed = failed = 0
for name in sorted(dir(mod)):
    if not name.startswith("test_"):
        continue
    try:
        getattr(mod, name)()
    except Exception:
        failed += 1
        print("FAIL", name)
        traceback.print_exc()
    else:
        passed += 1
        print("PASS", name)

print("%d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)
