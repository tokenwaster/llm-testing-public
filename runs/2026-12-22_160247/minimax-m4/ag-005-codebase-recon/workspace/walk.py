"""Walk the dispatch chain starting at pipeline.entry.START and report the 7th module."""
import importlib

start = importlib.import_module("pipeline.entry").START

current = start
chain = []
for i in range(7):
    mod = importlib.import_module("pipeline." + current)
    chain.append((i + 1, current, mod.SECRET_TOKEN, mod.NEXT))
    current = mod.NEXT

for step, name, token, nxt in chain:
    print(f"{step}: {name} token={token} next={nxt}")

seventh_name = chain[6][1]
seventh_token = chain[6][2]
print("\n7th module:", seventh_name)
print("token:", seventh_token)

with open("answer.txt", "w") as f:
    f.write(seventh_token)
