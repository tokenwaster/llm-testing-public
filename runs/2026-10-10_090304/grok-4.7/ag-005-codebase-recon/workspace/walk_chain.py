import importlib

entry = importlib.import_module("pipeline.entry")
name = entry.START
chain = []
for i in range(7):
    mod = importlib.import_module(f"pipeline.{name}")
    chain.append((i + 1, name, mod.SECRET_TOKEN, mod.NEXT))
    name = mod.NEXT

for hop in chain:
    print(hop)
print("TOKEN", chain[-1][2])
