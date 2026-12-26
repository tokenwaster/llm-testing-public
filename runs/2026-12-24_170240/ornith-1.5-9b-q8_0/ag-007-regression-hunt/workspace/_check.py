import subprocess, sys
for m in ["pytest", "pytest-7", "pytest-8"]:
    r = subprocess.run([sys.executable, "-m", "pip", "show", m], capture_output=True, text=True)
    print(m, r.returncode, r.stdout[:200], r.stderr[:200])
