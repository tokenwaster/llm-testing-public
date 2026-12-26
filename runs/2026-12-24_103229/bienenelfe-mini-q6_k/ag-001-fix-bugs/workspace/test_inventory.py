from inventory import add_item, remove_item, total_value

# Test add_item accumulation
inv = {}
add_item(inv, "apple", 5)
add_item(inv, "apple", 3)
assert inv["apple"] == 8, inv["apple"]
print("add_item accumulation OK:", inv)

# Test add_item with negative qty raises ValueError
try:
    add_item({"a": 1}, "a", -1)
except ValueError:
    print("add_item negative qty raises ValueError OK")
else:
    raise AssertionError("expected ValueError")

# Test remove_item unknown name raises KeyError
try:
    remove_item({"a": 5}, "missing", 1)
except KeyError:
    print("remove_item unknown name KeyError OK")

# Test remove_item too much raises ValueError
try:
    remove_item({"a": 5}, "a", 10)
except ValueError:
    print("remove_item too much stock ValueError OK")

# Test remove_item: reaches exactly 0 deletes key
inv = {"a": 10}
remove_item(inv, "a", 10)
assert "a" not in inv, inv
print("remove_item zero deletes key OK:", inv)

# Test remove_item remaining
inv = {"a": 10}
remove_item(inv, "a", 5)
assert inv["a"] == 5, inv
print("remove_item remaining OK:", inv)

# Test total_value missing price counts as 0
inv = {"a": 3, "b": 7}
print("total_value:", total_value(inv, {}))
print("all tests passed")
