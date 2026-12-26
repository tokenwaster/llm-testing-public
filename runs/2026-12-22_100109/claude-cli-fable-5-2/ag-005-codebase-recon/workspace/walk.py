import ast, os

root = os.path.dirname(os.path.abspath(__file__))
pkg = os.path.join(root, 'pipeline')

def consts(name):
    with open(os.path.join(pkg, name + '.py'), encoding='utf-8') as f:
        src = f.read()
    out = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    try:
                        out[t.id] = ast.literal_eval(node.value)
                    except Exception:
                        out[t.id] = ('<non-literal>', ast.dump(node.value))
    return out, src

cur = consts('entry')[0]['START']
chain = []
for i in range(7):
    c, src = consts(cur)
    chain.append(cur)
    print(i + 1, cur, c)
    print('--- source ---')
    print(src)
    if i < 6:
        cur = c['NEXT']
        if cur is None:
            raise SystemExit('chain ended early')

token = c['SECRET_TOKEN']
with open(os.path.join(root, 'answer.txt'), 'w', encoding='utf-8', newline='') as f:
    f.write(str(token))
print('chain:', ' -> '.join(chain))
print('written:', repr(open(os.path.join(root, 'answer.txt'), encoding='utf-8').read()))
