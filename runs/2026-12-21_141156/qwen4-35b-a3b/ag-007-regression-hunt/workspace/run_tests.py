import sys, os, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import pytest
    sys.exit(pytest.main(["-v", "tests/test_toolkit.py"]))
except ImportError:
    loader = unittest.TestLoader()
    suite = loader.discover("tests")
    runner = unittest.TextTestRunner(verbosity=2)
    sys.exit(0 if runner.run(suite).wasSuccessful() else 1)
