import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Minimal pytest shim
class _raises:
    def __init__(self, exc): self.exc = exc
    def __enter__(self): return self
    def __exit__(self, t, v, tb):
        if t is None: raise AssertionError(f'{self.exc.__name__} not raised')
        if issubclass(t, self.exc): return True
        return False

class _pytest:
    class raises:
        def __new__(cls, exc): return _raises(exc)

sys.modules['pytest'] = type(sys)('pytest')
sys.modules['pytest'].raises = _raises
sys.modules['pytest'].fixture = lambda f: f

from tests.test_collkit import *

tests = [test_chunk, test_flatten, test_group_by, test_take_while,
         test_unique_values, test_partition_union, test_windows_first,
         test_unique_order, test_partition_orientation, test_windows_complete]

passed = failed = 0
for t in tests:
    try:
        t()
        print(f'PASS {t.__name__}')
        passed += 1
    except Exception as e:
        print(f'FAIL {t.__name__}: {e}')
        failed += 1

print(f'\n{passed} passed, {failed} failed')
