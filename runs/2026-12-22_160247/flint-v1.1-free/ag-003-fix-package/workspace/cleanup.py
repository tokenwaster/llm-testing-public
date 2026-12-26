import os

for f in ("repro.py", "verify.py"):
    if os.path.exists(f):
        os.remove(f)
        print("removed", f)
print("remaining:", os.listdir("."))
