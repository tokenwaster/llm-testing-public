import importlib

entry = importlib.import_module("pipeline.entry")
current = entry.START
print(f"START = {current}")

for i in range(1, 8):
    mod = importlib.import_module(f"pipeline.{current}")
    print(f"{i}: {current} NEXT={mod.NEXT} SECRET_TOKEN={mod.SECRET_TOKEN}")
    if i == 7:
        token = mod.SECRET_TOKEN
    current = mod.NEXT
    if current is None and i != 7:
        raise RuntimeError("Chain ended early")

with open("answer.txt", "w") as f:
    f.write(token)

print(f"Wrote answer.txt: {token}")
