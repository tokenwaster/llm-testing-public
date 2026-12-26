import importlib

mod = importlib.import_module("pipeline.entry")
start = mod.START
print("START =", start)

name = start
chain = []
for i in range(50):
    m = importlib.import_module("pipeline." + name)
    tok = m.SECRET_TOKEN
    nxt = m.NEXT
    chain.append((name, tok, nxt))
    print(i + 1, name, "token=", tok, "next=", nxt)
    if nxt is None:
        print("chain ended at", name)
        break
    name = nxt
