import subprocess, sys
try:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pytest"])
except Exception as e:
    print("pip install failed:", e)
