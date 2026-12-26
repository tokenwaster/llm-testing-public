import os
for f in ("final_check.py", "cleanup.py"):
    try:
        os.remove(f); print("removed", f)
    except OSError as e:
        print("skip", f, e)
for root, dirs, files in os.walk("__pycache__", topdown=False):
    for fn in files:
        os.remove(os.path.join(root, fn))
    for d in dirs:
        os.rmdir(os.path.join(root, d))
if os.path.isdir("__pycache__"):
    os.rmdir("__pycache__")
print("remaining:", sorted(os.listdir(".")))
