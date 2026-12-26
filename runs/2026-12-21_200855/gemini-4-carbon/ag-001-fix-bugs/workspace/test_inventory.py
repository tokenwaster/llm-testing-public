import inventory as inv_mod

# Test add_item
inv = {}
res = inv_mod.add_item(inv, "apple", 5)
assert res is inv and inv == {"apple": 5}
inv_mod.add_item(inv, "apple", 3)
assert inv == {"apple": 8}
inv_mod.add_item(inv, "banana", 0)
assert inv == {"apple": 8, "banana": 0}

try:
    inv_mod.add_item(inv, "apple", -1)
    assert False, "Expected ValueError"
except ValueError:
    pass

# Test remove_item
res = inv_mod.remove_item(inv, "banana", 0)
assert res is inv and "banana" not in inv

inv_mod.remove_item(inv, "apple", 3)
assert inv == {"apple": 5}

try:
    inv_mod.remove_item(inv, "apple", 6)
    assert False, "Expected ValueError"
except ValueError:
    pass

try:
    inv_mod.remove_item(inv, "missing", 1)
    assert False, "Expected KeyError"
except KeyError:
    pass

inv_mod.remove_item(inv, "apple", 5)
assert inv == {}

# Test total_value
assert inv_mod.total_value({}, {"apple": 1.5}) == 0.0
assert isinstance(inv_mod.total_value({}, {}), float)

inv = {"apple": 4, "banana": 2, "unpriced": 10}
prices = {"apple": 1.25, "banana": 0.5, "extra": 99.0}
val = inv_mod.total_value(inv, prices)
assert val == 6.0 and isinstance(val, float)

print("All tests passed!")
