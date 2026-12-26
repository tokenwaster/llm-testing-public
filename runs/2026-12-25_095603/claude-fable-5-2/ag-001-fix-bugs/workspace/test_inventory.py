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
assert add_item(inv, "apple", 3) is inv
assert inv == {"apple": 3}
add_item(inv, "apple", 2)
assert inv == {"apple": 5}, inv
add_item(inv, "pear", 0)
assert inv == {"apple": 5, "pear": 0}
assert raises(ValueError, add_item, inv, "apple", -1)
assert inv["apple"] == 5

# remove_item
inv = {"apple": 5, "pear": 2}
assert remove_item(inv, "apple", 2) is inv
assert inv == {"apple": 3, "pear": 2}
assert raises(KeyError, remove_item, inv, "kiwi", 1)
assert raises(ValueError, remove_item, inv, "apple", 4)
assert inv == {"apple": 3, "pear": 2}
remove_item(inv, "apple", 3)
assert inv == {"pear": 2}

# total_value
inv = {"apple": 3, "pear": 2, "mystery": 10}
prices = {"apple": 0.5, "pear": 2, "unused": 99}
v = total_value(inv, prices)
assert v == 5.5, v
assert isinstance(v, float)
assert total_value({}, {}) == 0.0
assert isinstance(total_value({}, {}), float)
assert isinstance(total_value({"a": 2}, {"a": 3}), float)

print("all tests passed")
