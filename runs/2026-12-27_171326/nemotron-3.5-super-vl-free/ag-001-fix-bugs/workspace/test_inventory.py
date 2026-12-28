from inventory import add_item, remove_item, total_value

# add_item accumulates
inv = {}
add_item(inv, "apple", 3)
add_item(inv, "apple", 2)
assert inv == {"apple": 5}, inv

# add_item negative qty raises ValueError
try:
    add_item(inv, "banana", -1)
    assert False, "should have raised"
except ValueError:
    pass

# remove_item unknown name raises KeyError
try:
    remove_item(inv, "ghost", 1)
    assert False
except KeyError:
    pass

# remove_item too much raises ValueError
try:
    remove_item(inv, "apple", 100)
    assert False
except ValueError:
    pass

# remove_item deletes key at 0
remove_item(inv, "apple", 5)
assert inv == {}, inv

# remove_item partial
add_item(inv, "pear", 10)
remove_item(inv, "pear", 4)
assert inv == {"pear": 6}, inv

# total_value missing prices count as 0
inv = {"apple": 2, "orange": 3}
assert total_value(inv, {"apple": 1.5}) == 3.0, total_value(inv, {"apple": 1.5})

# total_value normal
assert total_value({"a": 2, "b": 3}, {"a": 1.5, "b": 2}) == 9.0

print("All tests passed")