import inventory as inv

# add_item accumulates
d = {}
assert inv.add_item(d, "apple", 5) is d
assert d == {"apple": 5}
inv.add_item(d, "apple", 3)
assert d == {"apple": 8}, d
inv.add_item(d, "pear", 0)
assert d == {"apple": 8, "pear": 0}, d
try:
    inv.add_item(d, "x", -1)
    assert False
except ValueError:
    pass

# remove_item
assert inv.remove_item(d, "apple", 3) is d
assert d == {"apple": 5, "pear": 0}
inv.remove_item(d, "apple", 5)
assert "apple" not in d, d
try:
    inv.remove_item(d, "missing", 1)
    assert False
except KeyError:
    pass
inv.add_item(d, "apple", 2)
try:
    inv.remove_item(d, "apple", 3)
    assert False
except ValueError:
    pass
assert d == {"apple": 2, "pear": 0}

# total_value: missing prices count as 0
prices = {"apple": 1.5}
assert inv.total_value(d, prices) == 3.0
assert isinstance(inv.total_value({}, {}), float)
assert inv.total_value({"pear": 4, "apple": 2}, {}) == 0.0
assert inv.total_value({"apple": 2, "pear": 4}, prices) == 3.0

print("all tests passed")