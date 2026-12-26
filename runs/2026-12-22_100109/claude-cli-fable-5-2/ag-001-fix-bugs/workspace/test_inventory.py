from inventory import add_item, remove_item, total_value


def raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    except Exception:
        return False
    return False


# add_item
inv = {}
assert add_item(inv, "a", 3) is inv
assert inv == {"a": 3}
add_item(inv, "a", 2)
assert inv == {"a": 5}, inv
add_item(inv, "b", 0)
assert inv == {"a": 5, "b": 0}, inv
assert raises(ValueError, add_item, inv, "a", -1)
assert inv["a"] == 5

# remove_item
inv = {"a": 5}
assert remove_item(inv, "a", 2) is inv
assert inv == {"a": 3}
assert raises(KeyError, remove_item, inv, "zzz", 1)
assert raises(ValueError, remove_item, inv, "a", 4)
assert inv == {"a": 3}
remove_item(inv, "a", 3)
assert inv == {}, inv

# total_value
assert total_value({"a": 2, "b": 3}, {"a": 1.5, "b": 2}) == 9.0
assert total_value({"a": 2, "missing": 10}, {"a": 1.5}) == 3.0
assert total_value({}, {}) == 0
assert isinstance(total_value({}, {}), float)
assert isinstance(total_value({"a": 1}, {"a": 2}), float)

print("ALL TESTS PASSED")
