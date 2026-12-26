import importlib, sys

sys.path.insert(0, '.')

import pipeline.entry as entry

START = entry.START
chain = []
seen = set()
cur = START
while cur is not None and cur not in seen:
    seen.add(cur)
    mod = importlib.import_module('pipeline.' + cur)
    chain.append((cur, mod.SECRET_TOKEN, mod.NEXT))
    cur = mod.NEXT

print("chain length:", len(chain))
for i, (name, tok, nxt) in enumerate(chain, 1):
    print(i, name, tok, nxt)

# 7th module
if len(chain) >= 7:
    token = chain[6][1]
    with open('answer.txt', 'w') as f:
        f.write(token)
    print("7th module:", chain[6][0], "token:", token)
