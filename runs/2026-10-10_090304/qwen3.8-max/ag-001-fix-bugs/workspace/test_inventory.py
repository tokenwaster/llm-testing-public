"""Quick checks for inventory.py against the specification."""
import inventory as inv


def expect_raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return True
    except Exception as e:  # wrong exception type
        raise AssertionError("expected %s, got %r" % (exc.__name__, e))
    raise AssertionError("expected %s, nothing raised" % exc.__name__)


# --- add_item -------------------------------------------------------------
d = {}
assert inv.add_item(d, "apple", 3) is d, "should return the same dict"
assert d == {"apple": 3}, d

# accumulates with existing quantity
inv.add_item(d, "apple", 2)
assert d == {"apple": 5}, d

# adding 0 is a no-op but still creates/keeps the key
inv.add_item(d, "pear", 0)
assert d == {"apple": 5, "pear": 0}, d

# negative qty raises ValueError
expect_raises(ValueError, inv.add_item, d, "apple", -1)
assert d == {"apple": 5, "pear": 0}, "inventory must be unchanged after error"

# --- remove_item ----------------------------------------------------------
d = {"apple": 5, "pear": 2}
assert inv.remove_item(d, "apple", 2) is d
assert d == {"apple": 3, "pear": 2}, d

# removing exactly the quantity deletes the key
inv.remove_item(d, "apple", 3)
assert d == {"pear": 2}, d

# unknown name -> KeyError
expect_raises(KeyError, inv.remove_item, d, "banana", 1)

# removing more than available -> ValueError, inventory untouched
expect_raises(ValueError, inv.remove_item, d, "pear", 5)
assert d == {"pear": 2}, d

# --- total_value ----------------------------------------------------------
assert inv.total_value({}, {}) == 0
assert inv.total_value({"apple": 2, "pear": 3}, {"apple": 1.5, "pear": 2}) == 9.0
# missing price counts as 0 instead of raising
assert inv.total_value({"apple": 2, "pear": 3}, {"apple": 1.5}) == 3.0
assert inv.total_value({"apple": 2}, {}) == 0
assert isinstance(inv.total_value({"apple": 2}, {"apple": 1.5}), float)

print("all tests passed")
