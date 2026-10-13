import importlib

mod = importlib.import_module("pipeline.entry")
current = mod.START
print("START:", current)
for i in range(1, 8):
    m = importlib.import_module(f"pipeline.{current}")
    print(f"{i}: {current} token={m.SECRET_TOKEN} next={m.NEXT}")
    if i == 7:
        print("ANSWER:", m.SECRET_TOKEN)
        with open("answer.txt", "w") as f:
            f.write(m.SECRET_TOKEN)
        break
    current = m.NEXT
    if current is None:
        print("Chain ended early at step", i)
        break
