import importlib

# Start at entry.START
current = "entry"
mod = importlib.import_module(f"pipeline.{current}")
start_name = mod.START

chain = []
names = []
node = start_name
for i in range(7):
    m = importlib.import_module(f"pipeline.{node}")
    names.append(node)
    chain.append(m.SECRET_TOKEN)
    nxt = getattr(m, "NEXT", None)
    if nxt is None:
        print("Chain ended early at step", i + 1)
        break
    node = nxt

print("Visited modules:", names)
print("Tokens:", chain)
answer = chain[6]
with open("answer.txt", "w") as f:
    f.write(answer)
print("7th module token written:", answer)
