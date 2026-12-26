import sys
sys.path.insert(0, '.')

from pipeline import entry
import importlib

START = entry.START
print(f"Start: {START}")

current = START
visited = []
for i in range(7):
    mod_name = current
    mod = importlib.import_module(f'pipeline.{mod_name}')
    token = mod.SECRET_TOKEN
    visited.append((mod_name, token))
    print(f"[{i+1}] {mod_name} -> SECRET_TOKEN = {token}")
    next_mod = mod.NEXT
    if next_mod is None:
        print(f"  (chain ends here at step {i+1})")
        break
    current = next_mod

print(f"\nVisited: {visited}")
print(f"\n7th module: {visited[6][0]}")
print(f"7th SECRET_TOKEN: {visited[6][1]}")
