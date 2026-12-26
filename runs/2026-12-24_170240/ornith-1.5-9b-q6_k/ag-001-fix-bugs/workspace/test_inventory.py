from inventory import add_item, remove_item, total_value

# Test add_item accumulation
inv = {}
add_item(inv, "apple", 3)
add_item(inv, "apple", 5)
assert inv == {"apple": 8}, f"accumulation failed: {inv}"
print("add_item accumulation OK")

# Test add_item negative
try:
    add_item(inv, "apple", -1)
    raise AssertionError("should have raised ValueError")
except ValueError:
    print("add_item negative OK")

# Test remove_item unknown
try:
    remove_item({}, "banana", 1)
    raise AssertionError("should have raised KeyError")
except KeyError:
    print("remove_item unknown OK")

# Test remove_item over quantity
inv2 = {"apple": 3}
try:
    remove_item(inv2, "apple", 5)
    raise AssertionError("should have raised ValueError")
except ValueError:
    print("remove_item over quantity OK")

# Test remove_item to zero deletes key
inv3 = {"apple": 3}
remove_item(inv3, "apple", 3)
assert "apple" not in inv3, f"key not deleted: {inv3}"
print("remove_item to zero deletes key OK")

# Test total_value with missing price counts as 0
inv4 = {"apple": 2, "banana": 3}
prices = {"apple": 1.5}
assert total_value(inv4, prices) == 3.0, f"missing price should be 0: {total_value(inv4, prices)}"
print("total_value missing price OK")

print("ALL TESTS PASSED")
