import importlib

name = "mod_27"
for i in range(7):
    mod = importlib.import_module(f"pipeline.{name}")
    print(i + 1, name, mod.SECRET_TOKEN, "NEXT=", mod.NEXT)
    name = mod.NEXT
