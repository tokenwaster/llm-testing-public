import dis, marshal, importlib.util, sys

for mod in ["core", "helpers"]:
    path = f"textstats/__pycache__/{mod}.cpython-314.pyc"
    with open(path, "rb") as f:
        data = f.read()
    code = marshal.loads(data[16:])
    print("=" * 40, mod)
    print("consts:", code.co_consts)
    for c in code.co_consts:
        if hasattr(c, "co_name"):
            print("---", c.co_name)
            dis.dis(c)
