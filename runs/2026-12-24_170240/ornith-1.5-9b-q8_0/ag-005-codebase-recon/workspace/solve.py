import importlib
import os

pkg = "pipeline"

# Load all modules
modules = {}
for f in sorted(os.listdir(pkg)):
    if f.endswith(".py") and f != "__init__.py":
        name = f[:-3]
        modules[name] = importlib.import_module(f"{pkg}.{name}")

START = modules["entry"].START
print("START =", START)

# Walk the chain: start counts as 1st, follow NEXT until we've visited 7 modules
visited = []
current = START
for i in range(7):
    visited.append(current)
    current = getattr(modules[current], "NEXT", None)
    if current is None:
        break

print("Visited chain:", visited)
assert len(visited) == 7, f"Expected 7 modules, got {len(visited)}"

seventh = visited[6]
token = modules[seventh].SECRET_TOKEN
print("7th module:", seventh)
print("Token:", token)

with open("answer.txt", "w") as fh:
    fh.write(token)

print("Wrote answer.txt")
