import importlib
import sys

sys.path.insert(0, 'pipeline')
from entry import START

current = START
tokens = []

for i in range(7):  # visit 7 modules total
    mod = importlib.import_module(f'pipeline.{current}')
    token = mod.SECRET_TOKEN
    tokens.append(token)
    next_mod = getattr(mod, 'NEXT', None)
    if i < 6:  # not after the 7th
        current = next_mod

print("Tokens in order:", tokens)
print("7th module token:", tokens[-1])