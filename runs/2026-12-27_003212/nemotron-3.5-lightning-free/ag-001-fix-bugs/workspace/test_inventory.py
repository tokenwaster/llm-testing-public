from inventory import add_item, remove_item, total_value

# Test add_item accumulation
inv = {}
add_item(inv, "apple", 3)
add_item(inv, "apple", 2)
assert inv == {"apple": 5}, f"Expected {{'apple': 5}}, got {inv}"
print("add_item accumulation: OK")

# Test add_item negative qty
try:
    add_item(inv, "apple", -1)
    assert False, "Should have raised ValueError"
except ValueError:
    print("add_item negative qty: OK")

# Test remove_item KeyError
inv2 = {"apple": 5}
try:
    remove_item(inv2, "banana", 1)
    assert False, "Should have raised KeyError"
except KeyError:
    print("remove_item KeyError: OK")

# Test remove_item ValueError (over-remove)
inv3 = {"apple": 2}
try:
    remove_item(inv3, "apple", 5)
    assert False, "Should have raised ValueError"
except ValueError:
    print("remove_item ValueError: OK")

# Test remove_item deletes key at 0
inv4 = {"apple": 3}
remove_item(inv4, "apple", 3)
assert inv4 == {}, f"Expected {{}}, got {inv4}"
print("remove_item deletes at 0: OK")

# Test total_value missing price counts as 0
inv5 = {"apple": 3, "banana": 2}
prices = {"apple": 1.0}
tv = total_value(inv5, prices)
assert tv == 3.0, f"Expected 3.0, got {tv}"
print("total_value missing price: OK")

# Test total_value normal
inv6 = {"apple": 3}
prices = {"apple": 2.5}
tv = total_value(inv6, prices)
assert tv == 7.5, f"Expected 7.5, got {tv}"
print("total_value normal: OK")

print("\nAll tests passed!")