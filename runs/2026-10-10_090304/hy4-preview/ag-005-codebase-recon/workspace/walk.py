import importlib

chain = []
mod = importlib.import_module("pipeline.entry")
name = mod.START

while name is not None:
    m = importlib.import_module("pipeline." + name)
    chain.append((name, m.SECRET_TOKEN))
    name = m.NEXT

for i, (n, t) in enumerate(chain, 1):
    print(f"{i}: {n} -> {t}")

print("\nTotal visited:", len(chain))
target = chain[6]
print("7th module:", target[0], "token:", target[1])

with open("answer.txt", "w") as f:
    f.write(target[1])
