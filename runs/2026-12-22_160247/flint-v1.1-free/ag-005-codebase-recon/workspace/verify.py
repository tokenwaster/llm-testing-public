import importlib, sys
sys.path.insert(0, '.')
import pipeline.entry as entry

chain = []
cur = entry.START
seen = set()
while cur is not None and cur not in seen:
    seen.add(cur)
    m = importlib.import_module('pipeline.' + cur)
    chain.append((cur, m.SECRET_TOKEN, m.NEXT))
    cur = m.NEXT

assert len(chain) >= 7, len(chain)
expected = chain[6][1]
actual = open('answer.txt').read()
print("chain:", [c[0] for c in chain])
print("7th module:", chain[6][0])
print("expected token:", repr(expected))
print("answer.txt content:", repr(actual))
assert actual.strip() == expected, (actual, expected)
print("VERIFIED OK")
