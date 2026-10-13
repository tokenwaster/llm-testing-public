import os

for f in os.listdir("."):
    if f.startswith("repro") or f.startswith("edge"):
        os.remove(f)

print("cleaned up")
