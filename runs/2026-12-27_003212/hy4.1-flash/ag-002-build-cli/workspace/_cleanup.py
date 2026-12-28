import os
print("cwd:", os.getcwd())
print("files:", os.listdir("."))
for name in ["_check.py", "empty.txt", "nowords.txt", "nonewline.txt", "ties.txt", "utf8.txt", "crlf.txt"]:
    try:
        os.remove(name)
        print("removed", name)
    except OSError as e:
        print("failed", name, e)
print("after:", os.listdir("."))
