import contextlib
import runpy
import sys
import types


@contextlib.contextmanager
def raises(exc):
    try:
        yield
    except exc:
        return
    raise AssertionError("did not raise")


sys.modules["pytest"] = types.SimpleNamespace(raises=raises)
ns = runpy.run_path("tests/test_collkit.py")
failed = 0
tests = [(n, f) for n, f in ns.items() if n.startswith("test_")]
for name, f in tests:
    try:
        f()
        print("PASS", name)
    except Exception as e:
        failed += 1
        print("FAIL", name, repr(e))
print(len(tests) - failed, "passed,", failed, "failed")
sys.exit(bool(failed))
