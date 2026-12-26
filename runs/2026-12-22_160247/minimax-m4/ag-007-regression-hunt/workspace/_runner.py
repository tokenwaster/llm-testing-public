"""Minimal pytest-compatible runner (pytest is unavailable in this env)."""
import sys
import traceback
import types
import importlib.util

# --- tiny pytest shim -------------------------------------------------------
pytest = types.ModuleType("pytest")


class _Raises:
    def __init__(self, exc):
        self.exc = exc

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        if et is None:
            raise AssertionError(f"DID NOT RAISE {self.exc}")
        return issubclass(et, self.exc)


pytest.raises = lambda exc: _Raises(exc)
sys.modules["pytest"] = pytest

# --- load the test module ---------------------------------------------------
path = sys.argv[1]
spec = importlib.util.spec_from_file_location("test_mod", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

names = [n for n in dir(mod) if n.startswith("test_")]
failed = []
for name in names:
    fn = getattr(mod, name)
    if not callable(fn):
        continue
    try:
        fn()
        print(f"PASS {name}")
    except Exception:
        failed.append(name)
        print(f"FAIL {name}")
        traceback.print_exc()

print(f"\n{len(names) - len(failed)} passed, {len(failed)} failed")
if failed:
    print("failed:", ", ".join(failed))
sys.exit(1 if failed else 0)
