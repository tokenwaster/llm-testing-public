import importlib

from pipeline.entry import START

current = START
chain = []
for i in range(7):
    module = importlib.import_module(f"pipeline.{current}")
    chain.append((current, module.NEXT, module.SECRET_TOKEN))
    if i < 6:
        current = module.NEXT

print("Chain (1-indexed):")
for idx, (name, nxt, token) in enumerate(chain, 1):
    print(f"{idx}. {name} -> {nxt}, token={token}")

seventh_token = chain[6][2]
with open("answer.txt", "w", encoding="utf-8") as f:
    f.write(seventh_token)

print("Wrote answer.txt:", repr(seventh_token))
