import os, shutil

here = os.path.dirname(os.path.abspath(__file__))
mine = {"_install_pytest.py", "run_tests.py", "_find_pytest.py",
        "_extra_checks.py", "cleanup.py"}
for name in os.listdir(here):
    p = os.path.join(here, name)
    if os.path.isfile(p):
        if name in mine:
            os.remove(p)
            print("removed file", name)
    elif os.path.isdir(p) and name == "__pycache__":
        shutil.rmtree(p)
        print("removed dir", name)
print("workspace now:", sorted(os.listdir(here)))
