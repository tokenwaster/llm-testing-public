import glob, os, sys

print("python:", sys.executable)
for pat in (r"C:\**\pytest\__init__.py", r"C:\**\pytest\*"):
    hits = glob.glob(pat, recursive=True)
    if hits:
        print(pat, "->", hits[:20])
        break
else:
    print("no pytest dir found")

for d in glob.glob(r"C:\**\site-packages", recursive=True):
    print("site-packages:", d)
