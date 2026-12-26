import sys, os, traceback, importlib.util, types


class _RaisesCtx:
    def __init__(self, exc):
        self.exc = exc

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        if et is None:
            raise AssertionError(f"DID NOT RAISE {self.exc}")
        return issubclass(et, self.exc)


class _PytestStub(types.ModuleType):
    class raises:
        def __new__(cls, exc):
            return _RaisesCtx(exc)


sys.modules["pytest"] = _PytestStub("pytest")

test_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "tests", "test_toolkit.py")
spec = importlib.util.spec_from_file_location("test_toolkit", test_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

names = [n for n in dir(mod) if n.startswith("test_")]
passed, failed = [], []
for name in sorted(names):
    try:
        getattr(mod, name)()
    except Exception:
        failed.append(name)
        print(f"FAIL {name}")
        traceback.print_exc()
    else:
        passed.append(name)
        print(f"PASS {name}")

print("=" * 60)
print(f"{len(passed)} passed, {len(failed)} failed out of {len(names)}")
sys.exit(1 if failed else 0)
