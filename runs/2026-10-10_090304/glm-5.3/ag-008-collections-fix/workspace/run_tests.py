import sys
sys.path.insert(0, ".")
from tests.test_collkit import *

fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
passed = failed = 0
for fn in fns:
    try:
        fn()
        print(f"PASS {fn.__name__}")
        passed += 1
    except Exception as e:
        print(f"FAIL {fn.__name__}: {type(e).__name__}: {e}")
        failed += 1
print(f"\n{passed} passed, {failed} failed, out of {len(fns)}")
sys.exit(1 if failed else 0)
