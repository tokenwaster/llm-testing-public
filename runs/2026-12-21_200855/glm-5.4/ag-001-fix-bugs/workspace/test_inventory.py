import inventory as inv


def expect_raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    except Exception as e:  # noqa
        raise AssertionError(f"expected {exc.__name__}, got {type(e).__name__}: {e}")
    raise AssertionError(f"expected {exc.__name__}, nothing raised")


# add_item accumulates
d = {}
assert inv.add_item(d, "apple", 3) is d
assert d == {"apple": 3}
inv.add_item(d, "apple", 2)
assert d == {"apple": 5}
inv.add_item(d, "pear", 0)
assert d == {"apple": 5, "pear": 0}
expect_raises(ValueError, inv.add_item, d, "x", -1)
assert "x" not in d

# remove_item
inv.remove_item(d, "apple", 5)
assert d == {"pear": 0}
inv.remove_item(d, "pear", 0)
assert d == {}
expect_raises(KeyError, inv.remove_item, d, "apple", 1)
expect_raises(ValueError, inv.remove_item, {"a": 2}, "a", 3)
expect_raises(ValueError, inv.remove_item, {"a": 2}, "a", -1)
assert inv.remove_item({"a": 2}, "a", 1) == {"a": 1}

# total_value
tv = inv.total_value({"a": 2, "b": 3, "c": 4}, {"a": 1.5, "c": 0.5})
assert tv == 2 * 1.5 + 4 * 0.5, tv
assert inv.total_value({}, {}) == 0
assert inv.total_value({"a": 2}, {}) == 0

print("all tests passed")
