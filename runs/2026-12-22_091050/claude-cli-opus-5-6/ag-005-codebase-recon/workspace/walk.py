import ast
import os

ROOT = os.path.dirname(os.path.abspath(__file__))


def consts(name):
    with open(os.path.join(ROOT, 'pipeline', name + '.py'), encoding='utf-8') as f:
        tree = ast.parse(f.read())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    out[t.id] = node.value.value
    return out


name = consts('entry')['START']
for hop in range(1, 8):
    c = consts(name)
    print(hop, name, 'NEXT=', c['NEXT'], 'TOKEN=', c['SECRET_TOKEN'])
    if hop == 7:
        break
    name = c['NEXT']
    if name is None:
        raise SystemExit('chain ended early')

path = os.path.join(ROOT, 'answer.txt')
with open(path, 'w', encoding='utf-8') as f:
    f.write(c['SECRET_TOKEN'])
with open(path, encoding='utf-8') as f:
    print('answer.txt:', repr(f.read()))
