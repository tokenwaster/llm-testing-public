import os
for f in ["_install.py", "_check.py", "_verify.py"]:
    try:
        os.remove(f)
        print("removed", f)
    except FileNotFoundError:
        pass
