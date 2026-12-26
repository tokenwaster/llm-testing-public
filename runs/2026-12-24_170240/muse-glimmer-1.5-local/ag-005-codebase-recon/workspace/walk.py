import importlib

from pipeline.entry import START

current = START
visited = []
for i in range(1, 8):
    mod = importlib.import_module(f"pipeline.{current}")
    visited.append((i, current, mod.SECRET_TOKEN, mod.NEXT))
    print(i, current, "token=", mod.SECRET_TOKEN, "next=", mod.NEXT)
    if i == 7:
        break
    current = mod.NEXT

token = visited[-1][2]
with open("answer.txt", "w") as f:
    f.write(token)
print("Wrote to answer.txt:", token)
