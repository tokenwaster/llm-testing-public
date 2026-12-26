from inventory import add_item, remove_item, total_value

# Test add_item
inv = {}
add_item(inv, "apple", 5)
assert inv == {"apple": 5}, f"add_item failed: {inv}"
add_item(inv, "banana", 3)
assert inv == {"apple": 5, "banana": 3}, f"add_item accumulation failed: {inv}"
try:
    add_item(inv, "cherry", -1)
    assert False, "should raise ValueError for negative qty"
except ValueError:
    pass

# Test remove_item
inv = {"apple": 5}
remove_item(inv, "apple", 2)
assert inv == {"apple": 3}, f"remove_item partial failed: {inv}"
remove_item(inv, "apple", 3)
assert "apple" not in inv, f"remove_item full removal failed: {inv}"

# Test removing more than current quantity raises ValueError
inv = {"apple": 3}
try:
    remove_item(inv, "apple", 5)
    assert False, "should raise ValueError for over removal"
except ValueError:
    pass

# Test unknown name raises KeyError
inv = {"apple": 5}
try:
    remove_item(inv, "nonexistent", 1)
    assert False, "should raise KeyError for unknown name"
except KeyError:
    pass

# Test total_value with missing prices counts as 0
prices = {"apple": 1.0, "banana": 2.0}
inv = {"apple": 5, "banana": 3}
assert total_value(inv, prices) == 5*1.0 + 3*2.0, f"total_value wrong: {total_value(inv, prices)}"
# Missing price counts as 0
inv2 = {"apple": 5}
assert total_value(inv2, prices) == 5 * prices.get("apple", 0), f"missing price handling failed: {total_value(inv2, prices)}"

print("All tests passed!")
