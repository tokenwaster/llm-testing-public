import os

keep = {"wordstats.py"}
for name in os.listdir("."):
    if name not in keep and os.path.isfile(name):
        try:
            os.remove(name)
        except OSError:
            pass
print("cleaned; remaining:", sorted(os.listdir(".")))
