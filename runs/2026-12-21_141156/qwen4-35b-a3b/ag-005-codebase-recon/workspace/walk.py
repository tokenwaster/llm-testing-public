import importlib
from pipeline import entry

mod = importlib.import_module(f"pipeline.{entry.START}")
tokens = []
for i in range(7):
    tokens.append((i+1, mod.__name__, mod.SECRET_TOKEN))
    if mod.NEXT is None:
        break
    mod = importlib.import_module(f"pipeline.{mod.NEXT}")

print(tokens)
with open("answer.txt", "w") as f:
    f.write(tokens[-1][2])