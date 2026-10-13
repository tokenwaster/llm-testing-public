import sys, os, pytest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.exit(pytest.main([os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests"), "-v"]))
