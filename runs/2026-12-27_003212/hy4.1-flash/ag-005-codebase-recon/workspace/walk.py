import importlib
from pipeline import entry

cur = entry.START
seen = []
for i in range(7):
    mod = importlib.import_module(f"pipeline.{cur}")
    token = mod.SECRET_TOKEN
    nxt = mod.NEXT
    seen.append((i + 1, cur, token, nxt))
    cur = nxt

for step in seen:
    print(step)

with open("answer.txt", "w") as f:
    f.write(seen[-1][2] + "\n")
