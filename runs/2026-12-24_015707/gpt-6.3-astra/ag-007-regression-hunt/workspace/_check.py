import sys, runpy, unittest, types
sys.dont_write_bytecode = True
sys.modules['pytest'] = types.SimpleNamespace(raises=unittest.TestCase().assertRaises)
tests = runpy.run_path('tests/test_toolkit.py')
suite = unittest.TestSuite(unittest.FunctionTestCase(f) for n,f in tests.items() if n.startswith('test_'))
result = unittest.TextTestRunner(verbosity=2).run(suite)
if not result.wasSuccessful(): sys.exit(1)
from pathlib import Path
Path(__file__).unlink()
