import sys, types, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class RaisesCtx:
    def __init__(self, exc):
        self.exc = exc
    def __enter__(self):
        return self
    def __exit__(self, et, ev, tb):
        if et is None:
            raise AssertionError('did not raise')
        return issubclass(et, self.exc)

pm = types.ModuleType('pytest')
pm.raises = lambda exc: RaisesCtx(exc)
sys.modules['pytest'] = pm

import tests.test_toolkit as t

names = [n for n in dir(t) if n.startswith('test_')]
passed = 0
failed = 0
for name in names:
    try:
        getattr(t, name)()
        print('PASS', name)
        passed += 1
    except Exception as e:
        print('FAIL', name, repr(e))
        failed += 1
print(passed, 'passed,', failed, 'failed')
