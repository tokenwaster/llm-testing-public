import importlib
import sys

sys.path.insert(0, ".")

start = importlib.import_module("pipeline.entry").START
print("START:", start)

visited = []
cur = start
while cur is not None and len(visited) < 7:
    m = importlib.import_module("pipeline." + cur)
    visited.append((cur, m.SECRET_TOKEN, m.NEXT))
    cur = m.NEXT

for i, (name, tok, nxt) in enumerate(visited, 1):
    print(f"{i}. {name}  token={tok}  NEXT={nxt}")

print("visited count:", len(visited))
if len(visited) >= 7:
    seventh = visited[6]
    print("7th module:", seventh[0], "token:", seventh[1])
    with open("answer.txt", "w") as f:
        f.write(seventh[1])
else:
    print("CHAIN TOO SHORT")
