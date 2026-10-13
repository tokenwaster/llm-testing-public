import importlib
from pipeline import entry

current = entry.START
visited = []
for step in range(7):
    mod = importlib.import_module(f"pipeline.{current}")
    visited.append((step + 1, current, mod.SECRET_TOKEN))
    current = mod.NEXT

for step, name, token in visited:
    print(step, name, token)

with open("answer.txt", "w") as f:
    f.write(visited[-1][2])
