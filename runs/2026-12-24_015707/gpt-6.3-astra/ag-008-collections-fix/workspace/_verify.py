import sys, runpy, unittest
from pathlib import Path
sys.dont_write_bytecode = True
try:
    import pytest
except ImportError:
    from types import SimpleNamespace
    sys.modules['pytest'] = SimpleNamespace(raises=unittest.TestCase().assertRaises)
if 'clean' in sys.argv:
    Path(__file__).unlink()
tests = runpy.run_path('tests/test_collkit.py')
suite = unittest.TestSuite(unittest.FunctionTestCase(f) for n,f in tests.items() if n.startswith('test_'))
raise SystemExit(not unittest.TextTestRunner().run(suite).wasSuccessful())
