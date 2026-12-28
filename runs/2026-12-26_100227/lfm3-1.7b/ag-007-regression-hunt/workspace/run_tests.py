import subprocess, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
subprocess.check_call([sys.executable, "-m", "pytest", "tests/test_toolkit.py", "-v"])
