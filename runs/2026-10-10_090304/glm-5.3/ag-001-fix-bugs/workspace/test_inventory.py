import inventory

inv = {}
assert inventory.add_item(inv, "a", 3) is inv
inventory.add_item(inv, "a", 2)
assert inv["a"] == 5
try:
    inventory.add_item(inv, "a", -1); assert False
except ValueError: pass
try:
    inventory.remove_item(inv, "x", 1); assert False
except KeyError: pass
try:
    inventory.remove_item(inv, "a", 6); assert False
except ValueError: pass
inventory.remove_item(inv, "a", 5)
assert "a" not in inv
inv = {"a": 2, "b": 3}
assert inventory.total_value(inv, {"a": 1.5}) == 3.0
assert isinstance(inventory.total_value(inv, {}), float)
print("all ok")