from contextlib import contextmanager
import runpy
import sys
import traceback
from types import ModuleType

@contextmanager
def raises(expected):
    try:
        yield
    except expected:
        return
    raise AssertionError(f'Expected {expected.__name__}')

sys.dont_write_bytecode = True
pytest = ModuleType('pytest')
pytest.raises = raises
sys.modules['pytest'] = pytest
suite = runpy.run_path('tests/test_toolkit.py')
passed = failed = 0
for name, test in suite.items():
    if name.startswith('test_') and callable(test):
        try:
            test()
        except Exception:
            traceback.print_exc()
            failed += 1
        else:
            passed += 1
print(f'{passed} passed, {failed} failed')
if not failed:
    from pathlib import Path
    Path(__file__).unlink()
raise SystemExit(bool(failed))
