from inventory import add_item, remove_item, total_value

# Test add_item accumulation
inv = {}
add_item(inv, "apple", 5)
assert inv == {"apple": 5}, f"Expected {{'apple': 5}}, got {inv}"
add_item(inv, "apple", 3)
assert inv == {"apple": 8}, f"Expected {{'apple': 8}}, got {inv}"

# Test add_item negative qty
try:
    add_item(inv, "apple", -1)
    assert False, "Should have raised ValueError"
except ValueError:
    pass

# Test remove_item unknown name
try:
    remove_item(inv, "banana", 1)
    assert False, "Should have raised KeyError"
except KeyError:
    pass

# Test remove_item more than current qty
inv2 = {"apple": 3}
try:
    remove_item(inv2, "apple", 5)
    assert False, "Should have raised ValueError"
except ValueError:
    pass

# Test remove_item exactly to 0 (key deleted)
remove_item(inv2, "apple", 3)
assert "apple" not in inv2, f"Expected 'apple' removed, got {inv2}"

# Test remove_item less than current qty
add_item(inv2, "apple", 5)
remove_item(inv2, "apple", 2)
assert inv2 == {"apple": 3}, f"Expected {{'apple': 3}}, got {inv2}"

# Test total_value with missing price = 0 (not raised)
inv3 = {"apple": 5, "banana": 2}
prices = {"apple": 1.0}
assert total_value(inv3, prices) == 5.0, f"Expected 5.0, got {total_value(inv3, prices)}"

print("All tests passed!")
