import subprocess, sys
r = subprocess.run([sys.executable, "-m", "pip", "install", "pytest"],
                   capture_output=True, text=True)
print("rc:", r.returncode)
print(r.stdout[-2000:])
print(r.stderr[-2000:])
