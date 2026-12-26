import pytest, sys
sys.exit(pytest.main(["tests/test_toolkit.py", "-v", "-p", "no:cacheprovider"]))
