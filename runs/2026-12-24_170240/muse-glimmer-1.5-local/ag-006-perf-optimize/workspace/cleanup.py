import os
for f in ("test_perf.py", "check_fib.py", "cleanup.py"):
    try:
        os.remove(f)
    except FileNotFoundError:
        pass
print("cleaned")
