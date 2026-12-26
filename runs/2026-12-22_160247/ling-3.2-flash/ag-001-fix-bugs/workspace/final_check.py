import sys
sys.path.insert(0, ".")
from inventory import add_item, remove_item, total_value

inv = {}
assert add_item(inv, "apple", 3) is inv
assert add_item(inv, "apple", 2) == {"apple": 5}
assert remove_item(inv, "apple", 5) == {}
assert total_value({"apple": 3, "cherry": 4}, {"apple": 2.0}) == 6.0
try:
    add_item(inv, "x", -1)
    raise AssertionError("expected ValueError")
except ValueError:
    pass
print("final check OK")
