import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.exit(pytest.main(["tests/test_toolkit.py", "-v"]))