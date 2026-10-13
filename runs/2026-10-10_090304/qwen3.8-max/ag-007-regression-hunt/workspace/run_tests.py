"""Dev helper: run the toolkit test suite from the workspace root.

Usage:  python run_tests.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pytest  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(pytest.main(["-v", "tests/test_toolkit.py"]))
