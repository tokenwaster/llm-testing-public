import ast
from pathlib import Path


def read_constant(path, name):
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == name
            for target in node.targets
        ):
            return ast.literal_eval(node.value)
    raise ValueError(f'{name} missing from {path}')


root = Path(__file__).resolve().parent
pipeline = root / 'pipeline'
module = read_constant(pipeline / 'entry.py', 'START')
for _ in range(6):
    module = read_constant(pipeline / f'{module}.py', 'NEXT')
token = read_constant(pipeline / f'{module}.py', 'SECRET_TOKEN')
assert (root / 'answer.txt').read_bytes() == token.encode('utf-8')
print(f'Verified answer.txt against seventh module: {module}')
