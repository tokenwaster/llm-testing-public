import os

for name in ["test_perf.py", "final_check.py", "cleanup.py"]:
    if os.path.exists(name):
        os.remove(name)
        print("removed", name)

# Also drop the stale __pycache__ so the workspace is clean
import shutil
if os.path.isdir("__pycache__"):
    shutil.rmtree("__pycache__")
    print("removed __pycache__")

print("remaining files:", sorted(os.listdir(".")))
