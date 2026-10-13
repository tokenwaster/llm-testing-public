import sys
import pytest

sys.exit(pytest.main(["tests/test_toolkit.py", "-q", "--no-header"]))
