import inventory as inv

# returns the same dict object (identity)
d = {}
r = inv.add_item(d, "x", 4)
assert r is d
r2 = inv.remove_item(d, "x", 2)
assert r2 is d and d == {"x": 2}

# add 0 units keeps existing
inv.add_item(d, "x", 0)
assert d == {"x": 2}

# remove exactly current qty -> deleted
inv.remove_item(d, "x", 2)
assert d == {}

# float return type even with int prices
assert isinstance(inv.total_value({"a": 3}, {"a": 2}), float)

# empty inventory -> 0.0
assert inv.total_value({}, {}) == 0.0

# remove returns inventory with other keys intact
d = {"a": 5, "b": 1}
inv.remove_item(d, "a", 5)
assert d == {"b": 1}

# add negative on existing raises and does not mutate
d = {"a": 5}
try:
    inv.add_item(d, "a", -2)
    raise SystemExit("FAIL")
except ValueError:
    pass
assert d == {"a": 5}

# remove unknown raises KeyError with the name
try:
    inv.remove_item({}, "zz", 1)
    raise SystemExit("FAIL")
except KeyError as e:
    assert "zz" in str(e)

# over-remove raises ValueError, state unchanged
d = {"a": 2}
try:
    inv.remove_item(d, "a", 5)
    raise SystemExit("FAIL")
except ValueError:
    pass
assert d == {"a": 2}

print("all edge checks ok")
