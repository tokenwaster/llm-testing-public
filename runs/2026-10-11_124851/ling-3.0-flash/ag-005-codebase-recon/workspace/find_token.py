import importlib

current = "pipeline.entry"
module = importlib.import_module(current)
start = module.START
print(f"START = {start}")

for i in range(7):
    mod_name = f"pipeline.{start}"
    module = importlib.import_module(mod_name)
    print(f"Step {i+1}: {start} -> NEXT={module.NEXT}, SECRET_TOKEN={module.SECRET_TOKEN}")
    if i == 6:
        # 7th module found
        with open("answer.txt", "w") as f:
            f.write(module.SECRET_TOKEN)
        print(f"\nWrote SECRET_TOKEN of 7th module ({start}) to answer.txt")
    start = module.NEXT
    if start is None:
        print("Chain ended early!")
        break
