from inventory import add_item, remove_item, total_value

# add_item accumulation
inv = {}
add_item(inv, "apple", 5)
add_item(inv, "apple", 3)
assert inv == {"apple": 8}, f"add accumulate failed: {inv}"

# add_item negative
try:
    add_item(inv, "apple", -1)
    raise AssertionError("add negative should raise ValueError")
except ValueError:
    pass

# remove_item normal
remove_item(inv, "apple", 3)
assert inv == {"apple": 5}, f"remove failed: {inv}"

# remove to zero deletes key
remove_item(inv, "apple", 5)
assert inv == {}, f"remove to zero should delete key: {inv}"

# remove unknown
try:
    remove_item(inv, "banana", 1)
    raise AssertionError("remove unknown should raise KeyError")
except KeyError:
    pass

# remove too many
add_item(inv, "pear", 2)
try:
    remove_item(inv, "pear", 3)
    raise AssertionError("remove too many should raise ValueError")
except ValueError:
    pass

# total_value missing price counts as 0
inv = {"apple": 2, "mystery": 10, "pear": 3}
assert total_value(inv, {"apple": 1.5, "pear": 2.0}) == 2 * 1.5 + 3 * 2.0, "total_value missing price failed"
assert total_value({}, {}) == 0
assert isinstance(total_value(inv, {}), (int, float))

print("All tests passed")
