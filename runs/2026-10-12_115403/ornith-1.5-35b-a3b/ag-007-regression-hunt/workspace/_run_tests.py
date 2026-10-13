import sys
sys.path.insert(0, ".")
import pytest
rc = pytest.main(["-v", "--no-header", "tests/test_toolkit.py"])
print("PYTEST_EXIT_CODE:", rc)
