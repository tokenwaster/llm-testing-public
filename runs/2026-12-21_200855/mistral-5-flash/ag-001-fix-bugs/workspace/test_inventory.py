from inventory import add_item, remove_item, total_value

# add_item: accumulates with existing quantity
inv = {}
assert add_item(inv, "apple", 5) is inv
assert inv == {"apple": 5}
add_item(inv, "apple", 3)
assert inv == {"apple": 8}, inv
add_item(inv, "banana", 2)
assert inv == {"apple": 8, "banana": 2}

# add_item: negative qty raises ValueError
for bad in (-1, -100):
    try:
        add_item(inv, "apple", bad)
    except ValueError:
        pass
    else:
        raise AssertionError("add_item accepted negative qty")
assert inv["apple"] == 8  # unchanged

# remove_item: normal removal
inv = {"apple": 8, "banana": 2}
assert remove_item(inv, "apple", 3) is inv
assert inv == {"apple": 5, "banana": 2}

# remove_item: exact 0 deletes the key
remove_item(inv, "banana", 2)
assert inv == {"apple": 5}, inv

# remove_item: unknown name raises KeyError
try:
    remove_item(inv, "cherry", 1)
except KeyError:
    pass
else:
    raise AssertionError("remove_item did not raise KeyError")

# remove_item: removing more than current raises ValueError
try:
    remove_item(inv, "apple", 6)
except ValueError:
    pass
else:
    raise AssertionError("remove_item allowed over-removal")
assert inv == {"apple": 5}  # unchanged

# total_value: sum of qty * price
inv = {"apple": 5, "banana": 2, "cherry": 4}
prices = {"apple": 1.5, "banana": 2.0, "cherry": 0.25}
assert total_value(inv, prices) == 5 * 1.5 + 2 * 2.0 + 4 * 0.25
assert isinstance(total_value(inv, prices), float) or total_value(inv, prices) == 12.5

# total_value: items missing from prices count as 0
assert total_value({"apple": 5, "mystery": 10}, {"apple": 2.0}) == 10.0
assert total_value({}, {}) == 0
assert total_value({"x": 3}, {}) == 0

print("All tests passed.")
