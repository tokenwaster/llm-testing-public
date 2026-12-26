import importlib
import os

base = os.path.join(os.path.dirname(__file__), "pipeline")

# Load all modules
modules = {}
for f in os.listdir(base):
    if f.endswith(".py") and f != "__init__.py":
        name = f[:-3]
        modules[name] = importlib.import_module("pipeline." + name)

START = modules["entry"].START
print("START =", START)

# Walk 7 modules total
current = START
visited = []
for i in range(7):
    visited.append(current)
    nxt = getattr(modules[current], "NEXT", None)
    print(f"{i+1}: {current} -> {nxt}")
    if nxt is None:
        break
    current = nxt

seventh = visited[-1]
token = getattr(modules[seventh], "SECRET_TOKEN")
print("7th module:", seventh)
print("Token:", token)

with open("answer.txt", "w") as fh:
    fh.write(token)

print("Written to answer.txt")
