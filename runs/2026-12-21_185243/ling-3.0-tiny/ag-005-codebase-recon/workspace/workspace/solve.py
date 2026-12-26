import sys
sys.path.insert(0, 'pipeline')

from entry import START

current = START
for i in range(6):
    import importlib
    mod = importlib.import_module(current)
    current = mod.NEXT
    if current is None:
        break

print(f"7th module: {current}")

# Load the module by name
import importlib
mod = importlib.import_module(current)
print(f"SECRET_TOKEN: {mod.SECRET_TOKEN}")
