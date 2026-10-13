import importlib
import sys

def load(name):
    mod = importlib.import_module(f'pipeline.{name}')
    return mod

start = 'mod_27'
print(f"Starting at: {start}")
visited = []
current = start
for i in range(7):
    mod = load(current)
    print(f"Step {i+1}: {current}", " -> NEXT:", getattr(mod, 'NEXT', None), "SECRET_TOKEN:", getattr(mod, 'SECRET_TOKEN', None))
    visited.append(current)
    current = getattr(mod, 'NEXT', None)
    if current is None:
        break

print("Visited chain:", visited)
