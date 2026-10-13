from inventory import add_item, remove_item, total_value

# add_item accumulating
inv = {}
add_item(inv, "apple", 5)
assert inv == {"apple": 5}, inv
add_item(inv, "apple", 3)
assert inv == {"apple": 8}, f"accumulate failed: {inv}"
print("add accumulate OK")

# add_item negative
try:
    add_item({}, "apple", -1)
    raise AssertionError("should have raised ValueError")
except ValueError:
    print("add negative OK")

# add_item returns inventory
inv2 = {}
ret = add_item(inv2, "x", 1)
assert ret is inv2
print("add returns OK")

# remove_item normal
inv = {"apple": 8}
remove_item(inv, "apple", 3)
assert inv == {"apple": 5}, inv
print("remove normal OK")

# remove to zero deletes key
remove_item(inv, "apple", 5)
assert inv == {}, inv
print("remove to zero OK")

# remove unknown -> KeyError
try:
    remove_item({}, "nope", 1)
    raise AssertionError("should have raised KeyError")
except KeyError:
    print("remove unknown OK")

# remove too many -> ValueError
try:
    remove_item({"apple": 2}, "apple", 5)
    raise AssertionError("should have raised ValueError")
except ValueError:
    print("remove too many OK")

# total_value normal
assert total_value({"apple": 2, "banana": 3}, {"apple": 1.5, "banana": 2.0}) == 2*1.5 + 3*2.0
print("total normal OK")

# total_value missing price counts as 0
assert total_value({"apple": 2, "mystery": 10}, {"apple": 1.5}) == 3.0, total_value({"apple": 2, "mystery": 10}, {"apple": 1.5})
print("total missing price OK")

# total empty
assert total_value({}, {}) == 0
print("total empty OK")

print("ALL TESTS PASSED")
