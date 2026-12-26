"""Independent verification: parse module sources with regex (no imports),
re-walk the chain from START, and compare with answer.txt."""
import re
from pathlib import Path

# 1) Determine START by regex from pipeline/entry.py
entry_src = Path("pipeline/entry.py").read_text()
m = re.search(r'^START\s*=\s*["\']([^"\']+)["\']', entry_src, re.M)
assert m, "START not found"
start = m.group(1)
print("START =", start)

# 2) Load NEXT / SECRET_TOKEN for every module from raw source text
mods = {}
for p in sorted(Path("pipeline").glob("mod_*.py")):
    src = p.read_text()
    nm = re.search(r'^SECRET_TOKEN\s*=\s*["\']([^"\']+)["\']', src, re.M)
    nx = re.search(r'^NEXT\s*=\s*(["\'][^"\']+["\']|None)', src, re.M)
    assert nm and nx, f"missing constants in {p}"
    next_val = None if nx.group(1) == "None" else nx.group(1).strip("\"'")
    mods[p.stem] = (nm.group(1), next_val)

print("modules found:", len(mods))

# 3) Walk the chain
visited = []
cur = start
while cur is not None:
    assert cur in mods, f"NEXT points to unknown module: {cur}"
    tok, nxt = mods[cur]
    visited.append((cur, tok))
    if cur in [v[0] for v in visited[:-1]]:
        raise AssertionError(f"cycle detected at {cur}")
    cur = nxt

print("full chain length:", len(visited))
for i, (name, tok) in enumerate(visited, 1):
    print(f"  {i}: {name} -> token {tok}")

assert len(visited) >= 7, "chain shorter than 7 modules"
expected_token = visited[6][1]
print("7th module:", visited[6][0], "expected token:", expected_token)

# 4) Cross-check against the imported-module walk and answer.txt
with open("answer.txt") as f:
    actual = f.read()

print("answer.txt repr:", repr(actual))
assert actual == expected_token, f"MISMATCH: answer.txt={actual!r} expected={expected_token!r}"
assert len(actual.splitlines()) == 1, "answer.txt must contain only the token"
print("VERIFIED: answer.txt matches the 7th module's SECRET_TOKEN exactly")
