from inventory import add_item, remove_item, total_value

# Test add_item accumulates
inv = {}
add_item(inv, 'apple', 3)
add_item(inv, 'apple', 2)
assert inv == {'apple': 5}, f"Expected 5, got {inv}"

# Test add_item negative raises
try:
    add_item(inv, 'x', -1)
    assert False, "Should have raised ValueError"
except ValueError:
    pass

# Test remove_item
remove_item(inv, 'apple', 3)
assert inv == {'apple': 2}
remove_item(inv, 'apple', 2)
assert inv == {}, "Key should be deleted at 0"

# Test remove unknown
try:
    remove_item(inv, 'banana', 1)
    assert False
except KeyError:
    pass

# Test remove too many
add_item(inv, 'pear', 1)
try:
    remove_item(inv, 'pear', 5)
    assert False
except ValueError:
    pass

# Test total_value with missing price
inv = {'apple': 3, 'banana': 2}
prices = {'apple': 1.5}
assert total_value(inv, prices) == 4.5, f"Got {total_value(inv, prices)}"

print('All tests passed.')
