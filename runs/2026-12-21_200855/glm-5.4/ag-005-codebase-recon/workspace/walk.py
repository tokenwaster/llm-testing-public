import importlib

from pipeline.entry import START

visited = []
name = START
for i in range(7):
    mod = importlib.import_module(f"pipeline.{name}")
    visited.append((name, getattr(mod, "SECRET_TOKEN", None), getattr(mod, "NEXT", None)))
    name = getattr(mod, "NEXT", None)

for idx, (n, tok, nxt) in enumerate(visited, 1):
    print(f"{idx:2d}. {n:8s} token={tok!r} next={nxt!r}")

seventh_name, seventh_token, _ = visited[6]
print("\n7th module:", seventh_name, "token:", seventh_token)

with open("answer.txt", "w") as f:
    f.write(seventh_token)
