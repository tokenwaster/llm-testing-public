from inventory import add_item, remove_item, total_value

# add_item accumulates
inv = {}
add_item(inv, "apple", 5)
add_item(inv, "apple", 3)
assert inv == {"apple": 8}, inv

# add_item negative raises ValueError
try:
    add_item(inv, "apple", -1)
    assert False, "should raise ValueError"
except ValueError:
    pass

# remove_item unknown name raises KeyError
try:
    remove_item(inv, "banana", 1)
    assert False, "should raise KeyError"
except KeyError:
    pass

# remove_item too much raises ValueError
try:
    remove_item(inv, "apple", 10)
    assert False, "should raise ValueError"
except ValueError:
    pass

# remove_item deletes key when reaching 0
inv2 = {"apple": 5}
remove_item(inv2, "apple", 5)
assert inv2 == {}, inv2

# remove_item partial
inv3 = {"apple": 10}
remove_item(inv3, "apple", 3)
assert inv3 == {"apple": 7}, inv3

# total_value missing prices count as 0
inv4 = {"apple": 5, "banana": 2}
prices = {"apple": 1.0}
assert total_value(inv4, prices) == 5.0, total_value(inv4, prices)

print("All tests passed!")
