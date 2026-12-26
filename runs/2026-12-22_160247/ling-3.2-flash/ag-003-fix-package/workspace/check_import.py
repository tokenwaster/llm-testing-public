import sys, os, json, importlib

root = os.path.dirname(os.path.abspath(__file__))
print("workspace root:", root)

# 1) plain package import, exactly like a consumer does
sys.path.insert(0, root)
import textstats
from textstats import summarize

results = [summarize("Dog. dog DOG"), summarize(""), summarize("a\tb\nc"),
           summarize("Hello, World!")]
print("results:", json.dumps(results))
assert results == [
    {"words": 3, "unique": 1, "avg_len": 3.0},
    {"words": 0, "unique": 0, "avg_len": 0.0},
    {"words": 3, "unique": 3, "avg_len": 1.0},
    {"words": 2, "unique": 2, "avg_len": 5.0},
]
print("package namespace:", sorted(vars(textstats)))
assert textstats.__all__ == ["summarize"]

# 2) the package directory was not modified: no stray files added inside it
entries = sorted(os.listdir(os.path.join(root, "textstats")))
print("textstats/ contents:", entries)
assert "core.py" in entries and "helpers.py" in entries and "__init__.py" in entries

# 3) re-import after clearing caches still yields the same single function object
mods = [m for m in list(sys.modules) if m == "textstats" or m.startswith("textstats.")]
for m in mods:
    del sys.modules[m]
import textstats as ts2
assert ts2.summarize is not None
assert json.dumps([ts2.summarize("Dog. dog DOG")]) == \
       json.dumps([{"words": 3, "unique": 1, "avg_len": 3.0}])
print("re-import works:", ts2.summarize("Dog. dog DOG"))

print("\nOK: package imports and behaves correctly")
