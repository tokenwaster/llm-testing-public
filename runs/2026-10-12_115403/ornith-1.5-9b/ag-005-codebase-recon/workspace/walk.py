import os
import importlib.util

base = os.path.join(os.path.dirname(__file__), "pipeline")

def load(modname):
    path = os.path.join(base, modname + ".py")
    spec = importlib.util.spec_from_file_location(modname, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

# Load entry directly
entry = load("entry")
start = entry.START
print("START =", start)

current = load(start)
visited = []
for i in range(7):
    visited.append(current.__name__)
    nxt = current.NEXT
    print(f"{i+1}: {current.__name__} -> NEXT={nxt}")
    if nxt is None:
        break
    current = load(nxt)

print("Chain:", visited)
token = current.SECRET_TOKEN
print("7th module:", current.__name__, "token:", token)

with open(os.path.join(os.path.dirname(__file__), "answer.txt"), "w") as f:
    f.write(token)

print("Wrote answer.txt")
