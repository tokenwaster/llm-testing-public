from importlib import import_module
from pathlib import Path
from pipeline.entry import START
name = START
for i in range(1, 8):
    print(i, name)
    module = import_module('pipeline.' + name)
    if i < 7:
        name = module.NEXT
out = Path('answer.txt')
out.write_bytes(module.SECRET_TOKEN.encode())
assert out.read_bytes() == module.SECRET_TOKEN.encode()
print('Verified')
