import os
d = os.path.dirname(os.path.abspath(__file__))
for name in ("verify.py", "cleanup.py"):
    p = os.path.join(d, name)
    if os.path.exists(p):
        os.remove(p)
print("remaining:", os.listdir(d))
