import inventory

# Test add_item
inv = {}
result = inventory.add_item(inv, 'apple', 5)
assert result == inv and inv['apple'] == 5, f"add_item failed: {inv}"

# Test add_item with existing key (accumulate)
inv = {'apple': 2}
result = inventory.add_item(inv, 'apple', 3)
assert result == inv and inv['apple'] == 5, f"add_item accumulate failed: {inv}"

# Test remove_item
inv = {'apple': 7}
result = inventory.remove_item(inv, 'apple', 2)
assert result == inv and inv['apple'] == 5, f"remove_item failed: {inv}"

# Test remove_item unknown name raises KeyError
try:
    inventory.remove_item(inv, 'banana', 1)
    assert False, "Should have raised KeyError"
except KeyError:
    pass

# Test remove_item more than current quantity raises ValueError
try:
    inv = {'apple': 3}
    inventory.remove_item(inv, 'apple', 5)
    assert False, "Should have raised ValueError"
except ValueError:
    pass

# Test total_value missing price counts as 0
inv = {'apple': 4}
result = inventory.total_value(inv, {})
assert result == 0, f"total_value missing price failed: {result}"

result = inventory.total_value(inv, {'apple': 2.5})
assert result == 10.0, f"total_value wrong: {result}"

print("All tests passed.")
