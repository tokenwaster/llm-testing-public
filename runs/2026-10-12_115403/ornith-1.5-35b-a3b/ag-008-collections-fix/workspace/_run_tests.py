import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "pytest", "-v", "tests/test_collkit.py"],
    capture_output=True, text=True, cwd=".",
)
print("STDOUT:")
print(result.stdout)
print("STDERR:")
print(result.stderr)
print("EXIT CODE:", result.returncode)
