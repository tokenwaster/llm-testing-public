import pytest
import sys
import os

# Add the current directory to sys.path so toolkit can be imported
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

if __name__ == "__main__":
    # This will run the tests in the tests directory
    pytest.main(["tests/test_toolkit.py"])
