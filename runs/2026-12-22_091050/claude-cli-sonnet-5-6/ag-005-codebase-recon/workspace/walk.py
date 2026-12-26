import ast, pathlib

def consts(name):
    tree = ast.parse(pathlib.Path('pipeline', name + '.py').read_text())
    return {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)}

mod = consts('entry')['START']
for i in range(6):
    print(mod)
    mod = consts(mod)['NEXT']
print(mod)
token = consts(mod)['SECRET_TOKEN']
pathlib.Path('answer.txt').write_text(token)
assert pathlib.Path('answer.txt').read_text() == token
print(token)
