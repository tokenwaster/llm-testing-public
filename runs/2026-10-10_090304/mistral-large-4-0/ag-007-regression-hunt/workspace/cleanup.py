import os, shutil, sys
sys.path.insert(0, os.getcwd())
for d in ("tests/__pycache__", "toolkit/__pycache__"):
    p = os.path.join(os.getcwd(), d)
    if os.path.isdir(p):
        shutil.rmtree(p)
        print("removed", d)
if os.path.exists("run_tests.py"):
    os.remove("run_tests.py")
    print("removed run_tests.py")
