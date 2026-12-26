import os, shutil

here = os.path.dirname(os.path.abspath(__file__))
print("files in root:", sorted(os.listdir(here)))
for root, dirs, files in os.walk(here):
    dirs.sort()
    for f in sorted(files):
        print(os.path.relpath(os.path.join(root, f), here))

# drop stale bytecode caches so the grader compiles from source
for root, dirs, files in os.walk(here):
    for d in list(dirs):
        if d == "__pycache__":
            shutil.rmtree(os.path.join(root, d))
            print("removed __pycache__:", os.path.join(root, d))
print("done")
