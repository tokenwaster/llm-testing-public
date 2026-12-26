import subprocess, sys
print(subprocess.run([sys.executable, "-m", "pytest", "tests/test_toolkit.py", "-q"],
                     capture_output=True, text=True).stdout)
