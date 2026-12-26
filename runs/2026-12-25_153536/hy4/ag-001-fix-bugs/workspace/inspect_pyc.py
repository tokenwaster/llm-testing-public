import dis
import marshal
import importlib.util
import pathlib

p = pathlib.Path("__pycache__/inventory.cpython-314.pyc")
data = p.read_bytes()
print("magic:", data[:4].hex(), "expected:", importlib.util.MAGIC_NUMBER.hex())
try:
    code = marshal.loads(data[16:])
    print("names:", code.co_names)
    dis.dis(code)
except Exception as e:
    print("failed to load:", type(e).__name__, e)
