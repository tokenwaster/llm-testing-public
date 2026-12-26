import importlib

from pipeline import entry

name = entry.START
print(f"START={name}")
visited = []
for i in range(7):
    mod = importlib.import_module(f"pipeline.{name}")
    visited.append((name, getattr(mod, "SECRET_TOKEN", None), getattr(mod, "NEXT", None)))
    print(f"{i+1}: {name} SECRET_TOKEN={mod.SECRET_TOKEN!r} NEXT={mod.NEXT!r}")
    nxt = mod.NEXT
    if i < 6:
        if nxt is None:
            print("Chain ended early!")
            break
        name = nxt

seventh = visited[6]
print("7th:", seventh)
with open("answer.txt", "w") as f:
    f.write(str(seventh[1]))
