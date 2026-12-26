import importlib, sys, os
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
name = importlib.import_module("pipeline.entry").START
for i in range(1, 8):
    m = importlib.import_module("pipeline." + name.replace("pipeline.", ""))
    print(i, name, repr(m.NEXT), repr(m.SECRET_TOKEN))
    name = m.NEXT
root = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(root, "answer.txt"), "w") as f:
    f.write(m.SECRET_TOKEN)
print(repr(open(os.path.join(root, "answer.txt")).read()))
