import importlib

# Read START from entry.py
entry = importlib.import_module("pipeline.entry")
current_name = entry.START

visited = []
for i in range(7):
    mod = importlib.import_module(f"pipeline.{current_name}")
    visited.append(current_name)
    token = mod.SECRET_TOKEN
    next_mod = mod.NEXT
    print(f"Step {i+1}: module={current_name}, token={token}, next={next_mod}")
    if i < 6:
        current_name = next_mod

print(f"\n7th module: {visited[-1]}")
print(f"SECRET_TOKEN of 7th module: {importlib.import_module(f'pipeline.{visited[-1]}').SECRET_TOKEN}")
