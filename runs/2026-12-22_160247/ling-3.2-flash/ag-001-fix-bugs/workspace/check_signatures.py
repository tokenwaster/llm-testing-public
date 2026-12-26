import inspect
import inventory

for fn, params in [
    (inventory.add_item, ["inventory", "name", "qty"]),
    (inventory.remove_item, ["inventory", "name", "qty"]),
    (inventory.total_value, ["inventory", "prices"]),
]:
    sig = inspect.signature(fn)
    actual = list(sig.parameters)
    print(fn.__name__, actual, "OK" if actual == params else "MISMATCH")

# extra edge cases
inv = {}
inventory.add_item(inv, "a", 0)
print("qty 0 creates key with 0:", inv == {"a": 0})

inv2 = {"a": 5}
try:
    inventory.remove_item(inv2, "a", 5)
    print("remove to 0 deletes:", inv2 == {})
except Exception as e:
    print("unexpected", e)

# remove negative qty is allowed (removes nothing) — spec silent; just show behaviour
inv3 = {"a": 5}
inventory.remove_item(inv3, "a", -2)
print("remove negative qty behaviour:", inv3)

# total_value returns float even for all-int inputs
print("float type:", type(inventory.total_value({"a": 2}, {"a": 3})) is float)

# chained calls
inv4 = {}
inventory.add_item(inventory.add_item(inv4, "x", 1), "x", 1)
print("chained add:", inv4 == {"x": 2})
