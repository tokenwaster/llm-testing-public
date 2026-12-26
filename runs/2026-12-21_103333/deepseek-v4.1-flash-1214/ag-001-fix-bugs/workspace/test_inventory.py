from inventory import add_item, remove_item, total_value

# add_item accumulates
inv = {}
assert add_item(inv, "apple", 3) == {"apple": 3}
assert add_item(inv, "apple", 2) == {"apple": 5}
assert inv == {"apple": 5}
assert add_item(inv, "pear", 1) == {"apple": 5, "pear": 1}

try:
    add_item(inv, "apple", -1)
    raise AssertionError("expected ValueError")
except ValueError:
    pass
assert inv == {"apple": 5, "pear": 1}

# remove_item
assert remove_item(inv, "apple", 2) == {"apple": 3, "pear": 1}
assert remove_item(inv, "apple", 3) == {"pear": 1}
assert "apple" not in inv

try:
    remove_item(inv, "ghost", 1)
    raise AssertionError("expected KeyError")
except KeyError:
    pass

try:
    remove_item(inv, "pear", 2)
    raise AssertionError("expected ValueError")
except ValueError:
    pass
assert inv == {"pear": 1}

try:
    remove_item(inv, "pear", -1)
    raise AssertionError("expected ValueError")
except ValueError:
    pass

# total_value, missing prices counted as 0
inv2 = {"apple": 2, "pear": 3, "mystery": 10}
val = total_value(inv2, {"apple": 1.5, "pear": 2.0})
assert abs(val - (2 * 1.5 + 3 * 2.0)) < 1e-9, val
assert total_value({}, {}) == 0
assert total_value({"x": 5}, {}) == 0
assert total_value({"x": 5}, {"x": 0.5}) == 2.5

print("all tests passed")
