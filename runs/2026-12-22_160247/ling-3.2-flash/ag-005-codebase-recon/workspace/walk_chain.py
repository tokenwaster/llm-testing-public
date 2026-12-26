import importlib
import sys

sys.path.insert(0, ".")

import pipeline.entry as entry

START = entry.START
visited = []
current = START

while current is not None and len(visited) < 7:
    mod = importlib.import_module(f"pipeline.{current}")
    visited.append((current, mod.SECRET_TOKEN))
    current = getattr(mod, "NEXT")

for i, (name, tok) in enumerate(visited, 1):
    print(i, name, tok)

if len(visited) < 7:
    print("ERROR: chain ended before 7 modules")
    sys.exit(1)

seventh = visited[6][1]
print("SEVENTH MODULE:", visited[6][0], "TOKEN:", seventh)

with open("answer.txt", "w") as f:
    f.write(seventh)
