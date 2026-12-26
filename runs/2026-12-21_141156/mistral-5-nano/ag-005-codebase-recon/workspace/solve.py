import importlib

from pipeline import entry

current = entry.START
visited = []
for i in range(7):
    mod = importlib.import_module(f"pipeline.{current}")
    visited.append((i + 1, current, mod.SECRET_TOKEN, mod.NEXT))
    if mod.NEXT is None:
        break
    current = mod.NEXT

for hop, name, token, nxt in visited:
    print(f"hop {hop}: {name} token={token} next={nxt}")

assert len(visited) == 7, f"chain ended early after {len(visited)} modules"
token7 = visited[6][2]
with open("answer.txt", "w") as f:
    f.write(token7)
print("7th module:", visited[6][1])
print("token written to answer.txt:", token7)
