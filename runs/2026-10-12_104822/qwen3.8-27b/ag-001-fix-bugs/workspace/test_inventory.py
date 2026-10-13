from inventory import add_item, remove_item, total_value

# --- add_item ---
inv = {}
r = add_item(inv, "apple", 5)
assert r is inv, "should return the inventory dict"
assert inv == {"apple": 5}, inv

# accumulates with existing quantity
add_item(inv, "apple", 3)
assert inv["apple"] == 8, inv

# separate keys coexist
add_item(inv, "pear", 2)
assert inv == {"apple": 8, "pear": 2}, inv

# zero qty on new item is allowed
add_item(inv, "plum", 0)
assert inv["plum"] == 0

# negative qty raises ValueError
try:
    add_item(inv, "apple", -1)
except ValueError:
    pass
else:
    raise AssertionError("add_item(-1) should raise ValueError")

# --- remove_item ---
inv = {"apple": 8, "pear": 2}
r = remove_item(inv, "apple", 3)
assert r is inv
assert inv["apple"] == 5, inv

# remove exactly all -> key deleted
remove_item(inv, "pear", 2)
assert "pear" not in inv, inv

# unknown name -> KeyError
try:
    remove_item(inv, "kiwi", 1)
except KeyError:
    pass
else:
    raise AssertionError("remove unknown should raise KeyError")

# removing more than available -> ValueError, and stock unchanged
try:
    remove_item(inv, "apple", 999)
except ValueError:
    pass
else:
    raise AssertionError("over-remove should raise ValueError")
assert inv["apple"] == 5, inv

# remove 0 -> no change
remove_item(inv, "apple", 0)
assert inv["apple"] == 5, inv

# --- total_value ---
prices = {"apple": 0.5, "pear": 1.25}
tv = total_value({"apple": 5, "pear": 2, "plum": 10}, prices)
assert abs(tv - (5 * 0.5 + 2 * 1.25 + 10 * 0)) < 1e-9, tv  # plum unpriced -> 0
assert isinstance(tv, float), type(tv)

# empty inventory -> 0.0
tv = total_value({}, prices)
assert tv == 0.0 and isinstance(tv, float), tv

# empty prices -> 0.0, no exception
tv = total_value({"apple": 5}, {})
assert tv == 0.0, tv

print("ALL TESTS PASSED")
