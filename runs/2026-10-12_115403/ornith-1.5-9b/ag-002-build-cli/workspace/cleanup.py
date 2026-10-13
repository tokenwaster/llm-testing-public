import os

for name in ["sample.txt", "sample2.txt", "empty.txt", "ties.txt", "nonewline.txt", "test_edge.py"]:
    try:
        os.remove(name)
        print("removed", name)
    except OSError:
        pass
