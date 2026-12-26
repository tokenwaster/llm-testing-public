import ast
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pipeline")


def consts(name):
    with open(os.path.join(ROOT, name + ".py"), encoding="utf-8") as f:
        src = f.read()
    out = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    try:
                        out[t.id] = ast.literal_eval(node.value)
                    except Exception:
                        out[t.id] = "<non-literal: %s>" % ast.dump(node.value)
    return out, src


cur = consts("entry")[0]["START"]
token = None
for i in range(1, 8):
    c, src = consts(cur)
    print(i, cur, c)
    print("---- source ----")
    print(src)
    print("----------------")
    token = c["SECRET_TOKEN"]
    if i < 7:
        cur = c["NEXT"]
        if cur is None:
            raise SystemExit("chain ended early at hop %d" % i)

with open(os.path.join(os.path.dirname(ROOT), "answer.txt"), "w", encoding="utf-8") as f:
    f.write(token)
print("7th module:", cur, "token:", token)
