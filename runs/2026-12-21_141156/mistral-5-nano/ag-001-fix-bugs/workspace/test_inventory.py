from inventory import add_item, remove_item, total_value

# add_item accumulates
inv = {}
add_item(inv, "apple", 5)
assert inv == {"apple": 5}, inv
add_item(inv, "apple", 3)
assert inv == {"apple": 8}, inv
add_item(inv, "banana", 2)
assert inv == {"apple": 8, "banana": 2}, inv
assert add_item(inv, "apple", 1) is inv  # returns same dict

# add_item negative qty raises ValueError
try:
    add_item(inv, "apple", -1)
    raise AssertionError("expected ValueError")
except ValueError:
    pass

# remove_item basic
inv = {"apple": 8, "banana": 2}
remove_item(inv, "apple", 3)
assert inv == {"apple": 5, "banana": 2}, inv

# remove to exactly zero deletes key
remove_item(inv, "apple", 5)
assert inv == {"banana": 2}, inv

# unknown name raises KeyError
try:
    remove_item(inv, "cherry", 1)
    raise AssertionError("expected KeyError")
except KeyError:
    pass

# removing more than stock raises ValueError
try:
    remove_item(inv, "banana", 3)
    raise AssertionError("expected ValueError")
except ValueError:
    pass
assert inv == {"banana": 2}, inv
assert remove_item(inv, "banana", 2) == {}  # returns inventory

# total_value
inv = {"apple": 3, "banana": 2}
prices = {"apple": 1.5, "banana": 2.0}
assert total_value(inv, prices) == 3 * 1.5 + 2 * 2.0

# missing price counts as 0
assert total_value({"apple": 3, "mystery": 10}, prices) == 4.5

# empty inventory
assert total_value({}, prices) == 0

print("All tests passed!")
