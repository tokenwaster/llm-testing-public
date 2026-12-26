from inventory import add_item, remove_item, total_value


def raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    return False


inv = {}
assert add_item(inv, "a", 2) is inv
add_item(inv, "a", 3)
assert inv == {"a": 5}
assert raises(ValueError, add_item, inv, "a", -1)
assert inv == {"a": 5}

assert remove_item(inv, "a", 2) is inv
assert inv == {"a": 3}
assert raises(KeyError, remove_item, inv, "zzz", 1)
assert raises(ValueError, remove_item, inv, "a", 4)
assert inv == {"a": 3}
remove_item(inv, "a", 3)
assert inv == {}

assert total_value({"a": 2, "b": 3}, {"a": 1.5}) == 3.0
assert total_value({}, {}) == 0
assert isinstance(total_value({}, {}), float)

print("all tests passed")
