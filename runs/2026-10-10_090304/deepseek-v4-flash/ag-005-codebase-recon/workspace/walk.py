import importlib
import pipeline.entry as entry

name = entry.START
seen = []
for i in range(7):
    mod = importlib.import_module(f"pipeline.{name}")
    token = mod.SECRET_TOKEN
    nxt = mod.NEXT
    seen.append((i + 1, name, token, nxt))
    name = nxt

for step, name, token, nxt in seen:
    print(step, name, token, nxt)

seventh = seen[-1]
with open("answer.txt", "w") as f:
    f.write(seventh[2])
print("wrote", seventh[2])