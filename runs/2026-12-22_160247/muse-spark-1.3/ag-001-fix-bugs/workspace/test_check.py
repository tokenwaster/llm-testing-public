from inventory import add_item, remove_item, total_value

# add_item accumulating
inv = {}
add_item(inv, "apple", 5)
assert inv == {"apple": 5}, inv
add_item(inv, "apple", 3)
assert inv == {"apple": 8}, inv

# add_item negative raises
try:
    add_item(inv, "apple", -1)
    raise AssertionError("should have raised ValueError")
except ValueError:
    pass

# remove_item normal
remove_item(inv, "apple", 3)
assert inv == {"apple": 5}, inv

# remove_item too many raises
try:
    remove_item(inv, "apple", 10)
    raise AssertionError("should have raised ValueError")
except ValueError:
    pass

# remove_item unknown raises KeyError
try:
    remove_item(inv, "banana", 1)
    raise AssertionError("should have raised KeyError")
except KeyError:
    pass

# remove to exactly 0 deletes key
remove_item(inv, "apple", 5)
assert inv == {}, inv
assert "apple" not in inv

# total_value with missing prices = 0
inv2 = {"apple": 2, "banana": 3}
prices = {"apple": 1.5}
assert total_value(inv2, prices) == 2*1.5 + 0, total_value(inv2, prices)
assert total_value({}, prices) == 0
assert total_value({"apple": 2}, {"apple": 2.0}) == 4.0

print("All tests passed")
