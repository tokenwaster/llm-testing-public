from inventory import add_item, remove_item, total_value

# Test add_item accumulates
inv = {}
add_item(inv, "apple", 5)
assert inv == {"apple": 5}, f"Expected {{'apple': 5}}, got {inv}"
add_item(inv, "apple", 3)
assert inv == {"apple": 8}, f"Expected {{'apple': 8}}, got {inv}"

# Test add_item raises ValueError for negative qty
try:
    add_item(inv, "banana", -1)
    assert False, "Should have raised ValueError"
except ValueError:
    pass

# Test remove_item
inv2 = {"apple": 5, "banana": 3}
remove_item(inv2, "apple", 2)
assert inv2 == {"apple": 3, "banana": 3}, f"Got {inv2}"
remove_item(inv2, "apple", 3)
assert "apple" not in inv2, f"apple should be deleted, got {inv2}"

# Test remove_item raises KeyError for unknown item
try:
    remove_item(inv2, "orange", 1)
    assert False, "Should have raised KeyError"
except KeyError:
    pass

# Test remove_item raises ValueError for too many
try:
    remove_item(inv2, "banana", 5)
    assert False, "Should have raised ValueError"
except ValueError:
    pass

# Test total_value with missing price
inv3 = {"apple": 4, "banana": 2}
prices = {"apple": 1.5}
assert total_value(inv3, prices) == 6.0, f"Expected 6.0, got {total_value(inv3, prices)}"

# Test total_value with all prices present
prices2 = {"apple": 1.5, "banana": 0.5}
assert total_value(inv3, prices2) == 7.0, f"Expected 7.0, got {total_value(inv3, prices2)}"

print("All tests passed!")
