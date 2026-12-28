import sys
sys.path.insert(0, '/workspace')

from inventory import add_item, remove_item, total_value

# Test add_item - accumulation
inv = {}
inv = add_item(inv, 'widget', 5)
inv = add_item(inv, 'widget', 3)
assert inv == {'widget': 8}, f"Expected {{'widget': 8}}, got {inv}"

# Test add_item - new item
inv = add_item(inv, 'gear', 2)
assert inv == {'widget': 8, 'gear': 2}, f"Expected {{'widget': 8, 'gear': 2}}, got {inv}"

# Test add_item - negative qty raises ValueError
try:
    add_item(inv, 'widget', -1)
    assert False, "Expected ValueError for negative qty"
except ValueError:
    pass

# Test remove_item - normal removal
inv = {'widget': 8, 'gear': 2}
inv = remove_item(inv, 'widget', 5)
assert inv == {'widget': 3, 'gear': 2}, f"Expected {{'widget': 3, 'gear': 2}}, got {inv}"

# Test remove_item - remove to zero and delete key
inv = {'widget': 3}
inv = remove_item(inv, 'widget', 3)
assert inv == {}, f"Expected {{}}, got {inv}"

# Test remove_item - unknown name raises KeyError
try:
    remove_item({'widget': 5}, 'nonexistent', 1)
    assert False, "Expected KeyError for unknown name"
except KeyError:
    pass

# Test remove_item - removing more than available raises ValueError
try:
    remove_item({'widget': 3}, 'widget', 5)
    assert False, "Expected ValueError for insufficient stock"
except ValueError:
    pass

# Test total_value - with prices
inv = {'widget': 5, 'gear': 2}
prices = {'widget': 10.0, 'gear': 5.0}
assert total_value(inv, prices) == 50.0 + 10.0, f"Expected 60.0, got {total_value(inv, prices)}"

# Test total_value - missing from prices counts as 0
inv = {'widget': 5, 'unknown_item': 3}
prices = {'widget': 10.0}
assert total_value(inv, prices) == 50.0, f"Expected 50.0, got {total_value(inv, prices)}"

# Test total_value - empty inventory
assert total_value({}, {}) == 0.0
assert total_value({'item': 10}, {}) == 0.0

print("All tests passed!")