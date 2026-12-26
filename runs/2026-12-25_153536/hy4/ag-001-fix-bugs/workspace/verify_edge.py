import inspect
import inventory

# Signatures preserved (no renames, no changed parameters)
for fn in (inventory.add_item, inventory.remove_item, inventory.total_value):
    print(fn.__name__, inspect.signature(fn))

# Exception precedence: unknown name -> KeyError even with a bad qty
for qty in (-1, 999):
    try:
        inventory.remove_item({}, "ghost", qty)
    except KeyError as e:
        print("unknown name precedence ok:", qty, repr(e))

# Negative qty on a key already at 0 is still rejected
try:
    inventory.remove_item({"x": 0}, "x", -5)
except ValueError as e:
    print("negative qty on zero-stock ok:", e)

# add_item with a pre-existing 0 and negative price handling
inv = {"free": 2, "paid": 3, "zero": 4}
print("mixed prices:", inventory.total_value(inv, {"paid": 2.5, "zero": 0}))
print("float return:", type(inventory.total_value({}, {})).__name__)

# Exact-zero deletion after full remove
inv = {"a": 1}
assert inventory.remove_item(inv, "a", 1) == {}
print("exact-zero deletion ok:", inv)
