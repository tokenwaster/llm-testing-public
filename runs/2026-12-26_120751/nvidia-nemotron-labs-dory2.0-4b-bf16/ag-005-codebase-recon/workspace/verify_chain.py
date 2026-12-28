import sys
sys.path.insert(0, '.')

from pipeline import entry
import importlib

start = entry.START
visited = []
current = start
while current and len(visited) < 7:
    mod = importlib.import_module(f"pipeline.{current}")
    visited.append(current)
    current = getattr(mod, 'NEXT', None)

print("Visited modules:", visited)
print("7th module:", visited[6])
mod7 = importlib.import_module(f"pipeline.{visited[6]}")
print("SECRET_TOKEN:", getattr(mod7, 'SECRET_TOKEN', 'NOT FOUND'))
