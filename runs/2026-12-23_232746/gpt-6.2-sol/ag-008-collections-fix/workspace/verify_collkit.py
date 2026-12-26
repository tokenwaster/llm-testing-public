import runpy
import sys
import types
from contextlib import contextmanager
from pathlib import Path

try:
    import pytest
except ModuleNotFoundError:
    @contextmanager
    def raises(expected):
        try:
            yield
        except expected:
            return
        raise AssertionError(f'Expected {expected.__name__}')

    pytest = types.ModuleType('pytest')
    pytest.raises = raises
    sys.modules['pytest'] = pytest
    suite = runpy.run_path('tests/test_collkit.py')
    tests = [test for name, test in suite.items() if name.startswith('test_')]
    for test in tests:
        test()
    print(f'{len(tests)} passed (direct execution; pytest unavailable)')
else:
    sys.exit(pytest.main(['-q', '-p', 'no:cacheprovider', 'tests/test_collkit.py']))
finally:
    Path(__file__).unlink()
