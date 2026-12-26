import importlib
from pipeline import entry

name = entry.START
for i in range(1, 8):
    m = importlib.import_module(f"pipeline.{name}")
    print(i, name, m.SECRET_TOKEN, "->", m.NEXT)
    if i == 7:
        token = m.SECRET_TOKEN
    else:
        name = m.NEXT

with open("answer.txt", "w") as f:
    f.write(token)
print("wrote:", token)
