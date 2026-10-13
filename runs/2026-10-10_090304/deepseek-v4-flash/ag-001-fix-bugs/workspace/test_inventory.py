import inventory as inv

# --- add_item accumulates ---
inv_ = {}
inv.add_item(inv_, "apple", 3)
inv.add_item(inv_, "apple", 2)
assert inv_ == {"apple": 5}, inv_
try:
    inv.add_item(inv_, "banana", -1)
    raise AssertionError("expected ValueError")
except ValueError:
    pass

# --- remove_item ---
inv_ = {"apple": 5, "banana": 0} if False else {"apple": 5}
inv_ = {"apple": 5, "pear": 2}
inv.remove_item(inv_, "apple", 3)
assert inv_ == {"apple": 2, "pear": 2}, inv_
inv.remove_item(inv_, "apple", 2)
assert inv_ == {"pear": 2}, inv_  # key deleted at exactly 0
try:
    inv.remove_item(inv_, "apple", 1)
    raise AssertionError("expected KeyError for unknown name")
except KeyError:
    pass
try:
    inv.remove_item({"x": 3}, "x", 4)
    raise AssertionError("expected ValueError for too much")
except ValueError:
    pass

# --- total_value with missing prices = 0 ---
inv_ = {"a": 2, "b": 3, "c": 4}
prices = {"a": 1.5, "c": 2.0}  # b missing -> 0
val = inv.total_value(inv_, prices)
assert val == 2 * 1.5 + 3 * 0 + 4 * 2.0 == 11.0, val

print("all tests passed")
