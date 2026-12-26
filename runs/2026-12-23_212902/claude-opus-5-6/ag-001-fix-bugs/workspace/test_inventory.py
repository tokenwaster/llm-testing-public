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
assert raises(KeyError, remove_item, inv, "x", 1)
assert raises(ValueError, remove_item, inv, "a", 6)
assert inv == {"a": 5}
assert remove_item(inv, "a", 2) is inv and inv == {"a": 3}
add_item(inv, "b", 4)
assert total_value(inv, {"a": 1.5}) == 4.5
assert remove_item(inv, "a", 3) == {"b": 4}
assert isinstance(total_value({}, {}), float)
print("all tests passed")
