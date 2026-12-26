from inventory import add_item, remove_item, total_value


def raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    return False


inv = {}
add_item(inv, "a", 2)
assert add_item(inv, "a", 3) == {"a": 5}
assert raises(ValueError, add_item, inv, "a", -1)
assert raises(KeyError, remove_item, inv, "x", 1)
assert raises(ValueError, remove_item, inv, "a", 6)
assert total_value({"a": 2, "b": 1}, {"a": 1.5}) == 3.0
assert remove_item(inv, "a", 5) == {}
print("OK")
