"""Small local test runner for environments without pytest installed."""
from contextlib import contextmanager
import runpy
import sys
import traceback
from types import SimpleNamespace


@contextmanager
def raises(expected):
    try:
        yield
    except expected:
        return
    except Exception as exc:
        raise AssertionError(f"expected {expected.__name__}, got {type(exc).__name__}") from exc
    raise AssertionError(f"expected {expected.__name__} to be raised")


sys.modules["pytest"] = SimpleNamespace(raises=raises)
namespace = runpy.run_path("tests/test_toolkit.py")
tests = [(name, value) for name, value in namespace.items()
         if name.startswith("test_") and callable(value)]
failures = 0
for name, test in tests:
    try:
        test()
    except Exception:
        failures += 1
        print(f"FAIL {name}")
        traceback.print_exc()
    else:
        print(f"PASS {name}")
print(f"\n{len(tests) - failures} passed, {failures} failed")
raise SystemExit(bool(failures))
