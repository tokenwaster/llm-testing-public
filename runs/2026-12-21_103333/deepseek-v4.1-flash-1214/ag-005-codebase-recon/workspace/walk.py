import importlib

entry = importlib.import_module("pipeline.entry")
cur = entry.START
chain = []
for i in range(7):
    mod = importlib.import_module(f"pipeline.{cur}")
    chain.append((cur, mod.NEXT, mod.SECRET_TOKEN))
    cur = mod.NEXT

for i, (name, nxt, tok) in enumerate(chain, 1):
    print(i, name, "->", nxt, tok)

target = chain[-1]
print("7th:", target[0], target[2])
with open("answer.txt", "w") as f:
    f.write(target[2])
