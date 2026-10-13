import os
import shutil

for f in ("test_inventory.py", "verify.py"):
    if os.path.exists(f):
        os.remove(f)
        print(f"removed {f}")

shutil.rmtree("__pycache__", ignore_errors=True)
print("removed __pycache__")
print("remaining:", sorted(os.listdir(".")))
