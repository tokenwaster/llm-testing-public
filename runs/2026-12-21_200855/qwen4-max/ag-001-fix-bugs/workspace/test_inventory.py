from inventory import add_item, remove_item, total_value

inv = {}
assert add_item(inv, "a", 3) is inv
add_item(inv, "a", 2)
assert inv == {"a": 5}
add_item(inv, "b", 0)
assert inv == {"a": 5, "b": 0}

try:
    add_item(inv, "a", -1)
    raise AssertionError("no ValueError")
except ValueError:
    pass
assert inv == {"a": 5, "b": 0}

remove_item(inv, "a", 5)
assert "a" not in inv
remove_item(inv, "b", 0)
assert "b" not in inv

try:
    remove_item(inv, "x", 1)
    raise AssertionError("no KeyError")
except KeyError:
    pass

add_item(inv, "c", 2)
try:
    remove_item(inv, "c", 3)
    raise AssertionError("no ValueError")
except ValueError:
    pass
assert inv == {"c": 2}

v = total_value({"c": 2, "d": 3}, {"c": 1.5})
assert v == 3.0 and isinstance(v, float)
assert total_value({}, {}) == 0.0
print("all tests passed")
