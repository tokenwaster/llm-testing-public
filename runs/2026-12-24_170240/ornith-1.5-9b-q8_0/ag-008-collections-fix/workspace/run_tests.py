import sys
import os
import glob
import importlib.util
import traceback

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

# Minimal pytest shim so test files that `import pytest` can load.
class _Raises:
    def __init__(self, exc):
        self.exc = exc
    def __enter__(self):
        return self
    def __exit__(self, et, ev, tb):
        return et is not None and issubclass(et, self.exc)

class _Approx:
    def __init__(self, val, rel=1e-6, abs=1e-9):
        self.val = val; self.rel = rel; self.abs = abs
    def __eq__(self, other):
        return abs(other - self.val) <= max(self.rel * abs(self.val), self.abs)

pytest = type("pytest", (), {
    "raises": lambda exc: _Raises(exc),
    "approx": lambda x: _Approx(x),
    "mark": lambda *a, **k: (lambda f: f),
})

def load_test_module(path):
    name = os.path.basename(path)[:-3]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

tests_dir = os.path.join(ROOT, "tests")
passed = 0
failed = 0
for path in sorted(glob.glob(os.path.join(tests_dir, "test_*.py"))):
    mod = load_test_module(path)
    for name in sorted(n for n in dir(mod) if n.startswith("test_")):
        fn = getattr(mod, name)
        if not callable(fn):
            continue
        try:
            fn()
            passed += 1
            print(f"PASS {name}")
        except Exception as e:
            failed += 1
            print(f"FAIL {name}: {e}")
            traceback.print_exc()

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
