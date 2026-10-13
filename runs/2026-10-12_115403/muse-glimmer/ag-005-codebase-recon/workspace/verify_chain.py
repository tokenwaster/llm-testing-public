import importlib.util
import os

base = 'pipeline'
# read entry
with open(os.path.join(base, 'entry.py')) as f:
    exec(f.read(), globals())
start = START

visited = []
current = start
for i in range(7):
    module_name = current
    # load module
    spec = importlib.util.spec_from_file_location(module_name, os.path.join(base, f'{module_name}.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    token = getattr(mod, 'SECRET_TOKEN')
    next_name = getattr(mod, 'NEXT')
    visited.append((module_name, token, next_name))
    current = next_name
    if current is None:
        break

for idx, (name, token, nxt) in enumerate(visited, start=1):
    print(idx, name, token, nxt)

print('7th token:', visited[6][1] if len(visited)>=7 else None)
