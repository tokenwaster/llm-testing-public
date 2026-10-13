import importlib
import pathlib

entry = importlib.import_module("pipeline.entry")

visited = []
name = entry.START
while name is not None:
    mod = importlib.import_module(f"pipeline.{name}")
    visited.append((name, mod.SECRET_TOKEN))
    if len(visited) == 7:
        break
    name = mod.NEXT

print("Chain walked:")
for i, (n, t) in enumerate(visited, 1):
    print(f"  {i}. {n} -> {t}")

assert len(visited) == 7, f"expected 7 modules, got {len(visited)}"
seventh_name, seventh_token = visited[6]
print(f"\n7th module: {seventh_name}")
print(f"7th token : {seventh_token}")

pathlib.Path("answer.txt").write_text(seventh_token)
print("\nWrote answer.txt")
