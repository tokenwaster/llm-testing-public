from inventory import add_item, remove_item, total_value

def expect(exc, fn, *a):
    try:
        fn(*a)
    except exc:
        return
    raise AssertionError(f"expected {exc} from {fn.__name__}{a}")

# add accumulates
inv = {}
add_item(inv, "apple", 5)
add_item(inv, "apple", 3)
assert inv == {"apple": 8}, inv
expect(ValueError, add_item, inv, "apple", -1)

# remove
inv = {"apple": 8}
remove_item(inv, "apple", 3)
assert inv == {"apple": 5}, inv
remove_item(inv, "apple", 5)
assert inv == {}, inv
expect(KeyError, remove_item, inv, "banana", 1)
inv = {"apple": 2}
expect(ValueError, remove_item, inv, "apple", 3)
assert inv == {"apple": 2}

# total_value missing prices = 0
assert total_value({"apple": 2, "banana": 3}, {"apple": 1.5}) == 3.0
assert total_value({}, {"apple": 1}) == 0
assert total_value({"x": 4}, {}) == 0

print("all tests pass")
