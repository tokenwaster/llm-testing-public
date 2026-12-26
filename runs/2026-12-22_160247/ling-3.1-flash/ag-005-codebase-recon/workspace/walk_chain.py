import importlib

START_MODULE = "pipeline.entry"

def get_const(module_name, const):
    mod = importlib.import_module(f"pipeline.{module_name}")
    return getattr(mod, const)

start = importlib.import_module("pipeline.entry").START
print(f"START = {start}")

current = start
visited = []
for i in range(7):
    token = get_const(current, "SECRET_TOKEN")
    nxt = get_const(current, "NEXT")
    visited.append((i + 1, current, token, nxt))
    print(f"Step {i+1}: module={current}, SECRET_TOKEN={token}, NEXT={nxt}")
    if nxt is None:
        print("Chain ended before 7 modules!")
        break
    current = nxt

seventh_token = visited[6][2]
print(f"\n7th module: {visited[6][1]}, token: {seventh_token}")

with open("answer.txt", "w") as f:
    f.write(seventh_token)

print("Wrote answer.txt")
