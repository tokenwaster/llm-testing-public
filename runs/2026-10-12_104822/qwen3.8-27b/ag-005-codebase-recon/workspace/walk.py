import importlib

pkg = "pipeline"
mod = importlib.import_module(f"{pkg}.entry")
name = mod.START
seen = []
visited = set()
while name is not None:
    if name in visited:
        break  # cycle guard
    visited.add(name)
    m = importlib.import_module(f"{pkg}.{name}")
    seen.append((name, m.NEXT, m.SECRET_TOKEN))
    name = m.NEXT
    if len(seen) >= 7:
        break

for i, (n, nxt, tok) in enumerate(seen, 1):
    print(i, n, "NEXT ->", nxt, "TOKEN:", tok)

sev = seen[6]
print("SEVENTH:", sev[0], sev[2])
with open("answer.txt", "w") as f:
    f.write(sev[2])
print("written to answer.txt")
