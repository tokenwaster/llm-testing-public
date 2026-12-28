import importlib

START = "mod_27"
chain = []
current = START
for _ in range(7):
    mod = importlib.import_module(f"pipeline.{current}")
    chain.append((current, mod.SECRET_TOKEN))
    current = mod.NEXT
    if current is None:
        break

for i, (name, tok) in enumerate(chain, 1):
    print(f"{i}: {name} -> {tok}")

if len(chain) == 7:
    with open("answer.txt", "w") as f:
        f.write(chain[6][1])
    print("Wrote answer:", chain[6][1])
