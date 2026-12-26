from inventory import add_item, remove_item, total_value

# Test add_item
inv = {}
add_item(inv, "apple", 5)
assert inv == {"apple": 5}, inv
add_item(inv, "banana", 3)
assert inv == {"apple": 5, "banana": 3}, inv
try:
    add_item(inv, "cherry", -1)
    assert False, "should raise ValueError"
except ValueError:
    pass

# Test remove_item
inv = {"apple": 5}
remove_item(inv, "apple", 2)
assert inv == {"apple": 3}, inv
remove_item(inv, "apple", 3)
assert inv == {}, inv
try:
    remove_item(inv, "nonexistent", 1)
    assert False, "should raise KeyError"
except KeyError:
    pass
# After deleting key, trying to remove again should be KeyError (unknown name)
try:
    remove_item(inv, "apple", 10)  # more than current quantity, but key missing
    assert False, "should raise KeyError"
except KeyError:
    pass

# Test total_value
inv = {"apple": 5, "banana": 3}
prices = {"apple": 2.0, "banana": 1.5}
assert total_value(inv, prices) == 5*2.0 + 3*1.5, total_value(inv, prices)
# missing price counts as 0
inv2 = {"apple": 5}
assert total_value(inv2, {}) == 0

print("All tests passed.")
