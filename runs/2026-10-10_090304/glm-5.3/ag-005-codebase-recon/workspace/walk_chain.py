import importlib

TARGET_HOPS = 7

current = None

# Read START from entry.py
entry = importlib.import_module("pipeline.entry")
current = entry.START
print("START =", current)

path = []
for i in range(1, TARGET_HOPS + 1):
    mod = importlib.import_module("pipeline." + current)
    path.append((i, current, mod.SECRET_TOKEN))
    print(f"step {i}: {current}  token={mod.SECRET_TOKEN}  NEXT={mod.NEXT}")
    nxt = mod.NEXT
    if nxt is None:
        print("Chain ended at step", i)
        break
    current = nxt

print()
print("Visited:", [p[1] for p in path])
print("7th module:", path[-1][1] if len(path) == TARGET_HOPS else "NOT ENOUGH MODULES")
print("7th SECRET_TOKEN:", path[-1][2] if len(path) == TARGET_HOPS else "N/A")

with open("answer.txt", "w") as f:
    f.write(path[-1][2])
print("\nWrote answer.txt")
