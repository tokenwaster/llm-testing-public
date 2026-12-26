from importlib import import_module
from pathlib import Path

current = import_module("pipeline.entry").START
visited = []
for _ in range(7):
    module = import_module(f"pipeline.{current}")
    visited.append((current, module.SECRET_TOKEN))
    current = module.NEXT

answer = visited[-1][1]
Path("answer.txt").write_text(answer, encoding="utf-8")
for index, (name, token) in enumerate(visited, 1):
    print(f"{index}: {name} -> {token}")
print(f"Answer: {answer!r}")
