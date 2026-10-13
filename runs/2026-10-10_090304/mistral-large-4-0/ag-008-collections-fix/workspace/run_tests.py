import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pytest

raise SystemExit(pytest.main(["-q", "-p", "no:cacheprovider", "tests/test_collkit.py"]))
