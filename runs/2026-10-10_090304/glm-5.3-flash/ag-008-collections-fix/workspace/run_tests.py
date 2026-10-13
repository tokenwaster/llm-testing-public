"""Convenience runner: `python run_tests.py` (workspace root must be importable)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main(["tests/test_collkit.py"]))
