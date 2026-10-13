import inventory as inv


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    assert cond, msg


inv_dict = {}

# add_item accumulates
r = inv.add_item(inv_dict, "apple", 5)
check(r is inv_dict, "add_item returns the same inventory object")
check(inv_dict["apple"] == 5, "add to empty -> 5")
inv.add_item(inv_dict, "apple", 3)
check(inv_dict["apple"] == 8, "accumulate with existing quantity 5+3=8")
inv.add_item(inv_dict, "banana", 2)
check(inv_dict == {"apple": 8, "banana": 2}, "separate items tracked")

# add_item negative
try:
    inv.add_item(inv_dict, "apple", -1)
    check(False, "add_item(-1) should raise ValueError")
except ValueError:
    check(True, "add_item(-1) raises ValueError")
check(inv_dict["apple"] == 8, "failed add leaves inventory unchanged")

# add zero
inv.add_item(inv_dict, "cherry", 0)
check(inv_dict["cherry"] == 0, "adding 0 creates key with 0")

# remove_item
r = inv.remove_item(inv_dict, "apple", 3)
check(r is inv_dict, "remove_item returns the same inventory object")
check(inv_dict["apple"] == 5, "remove 3 from 8 -> 5")

# exact zero deletes key
inv.remove_item(inv_dict, "apple", 5)
check("apple" not in inv_dict, "key deleted when quantity hits exactly 0")

# unknown name -> KeyError
try:
    inv.remove_item(inv_dict, "durian", 1)
    check(False, "unknown name should raise KeyError")
except KeyError:
    check(True, "unknown name raises KeyError")

# too much -> ValueError
try:
    inv.remove_item(inv_dict, "banana", 99)
    check(False, "over-removal should raise ValueError")
except ValueError:
    check(True, "over-removal raises ValueError")
check(inv_dict["banana"] == 2, "failed removal leaves inventory unchanged")

# total_value
inv_dict2 = {"a": 3, "b": 2}
check(inv.total_value(inv_dict2, {"a": 1.5, "b": 2.0}) == 8.5, "total_value basic")
check(isinstance(inv.total_value(inv_dict2, {"a": 1.5, "b": 2.0}), float), "returns float")
check(inv.total_value({"a": 4, "ghost": 7}, {"a": 2}) == 8, "missing prices count as 0")
check(inv.total_value({}, {}) == 0, "empty inventory -> 0")
check(inv.total_value({"a": 3}, {}) == 0, "all missing -> 0")

print("ALL TESTS PASSED")
