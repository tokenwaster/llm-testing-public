import importlib

current = importlib.import_module("pipeline.entry").START
visited = []

for i in range(7):
    mod = importlib.import_module(f"pipeline.{current}")
    visited.append((current, mod.SECRET_TOKEN))
    current = mod.NEXT
    if current is None:
        break

print("Chain:", visited)
token = visited[-1][1]
print("7th module token:", repr(token))

with open("answer.txt", "w") as f:
    f.write(token)
