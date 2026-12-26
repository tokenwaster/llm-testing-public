"""Dependency-free spec tests for inventory.py. Run: python test_inventory.py"""
import inventory
from inventory import add_item, remove_item, total_value


class expect_raises:
    def __init__(self, exc):
        self.exc = exc

    def __enter__(self):
        return self

    def __exit__(self, typ, value, tb):
        assert typ is not None, f"expected {self.exc.__name__}, nothing raised"
        assert issubclass(typ, self.exc), f"expected {self.exc.__name__}, got {typ.__name__}"
        return True


TESTS = []


def test(fn):
    TESTS.append(fn)
    return fn


@test
def add_accumulates_and_returns_same_dict():
    inv = {"apple": 3}
    assert add_item(inv, "apple", 4) is inv
    assert inv == {"apple": 7}
    add_item(inv, "pear", 2)
    assert inv == {"apple": 7, "pear": 2}


@test
def add_negative_raises_and_no_mutation():
    inv = {"apple": 3}
    with expect_raises(ValueError):
        add_item(inv, "apple", -1)
    with expect_raises(ValueError):
        add_item(inv, "new", -5)
    assert inv == {"apple": 3}


@test
def add_zero():
    inv = {}
    assert add_item(inv, "x", 0) == {"x": 0}
    add_item(inv, "x", 5)
    assert inv == {"x": 5}


@test
def remove_unknown_raises_keyerror():
    inv = {"apple": 3}
    with expect_raises(KeyError):
        remove_item(inv, "banana", 1)
    assert inv == {"apple": 3}


@test
def remove_over_qty_raises_and_no_mutation():
    inv = {"apple": 3}
    with expect_raises(ValueError):
        remove_item(inv, "apple", 4)
    assert inv == {"apple": 3}


@test
def remove_partial_and_full():
    inv = {"apple": 3, "pear": 2}
    assert remove_item(inv, "apple", 1) is inv
    assert inv == {"apple": 2, "pear": 2}
    remove_item(inv, "apple", 2)
    assert inv == {"pear": 2}
    assert "apple" not in inv


@test
def remove_zero_qty():
    inv = {"apple": 3}
    remove_item(inv, "apple", 0)
    assert inv == {"apple": 3}


@test
def remove_negative_qty_does_not_increase_stock():
    inv = {"apple": 3}
    with expect_raises(ValueError):
        remove_item(inv, "apple", -2)
    assert inv == {"apple": 3}


@test
def total_value_basic():
    assert total_value({"a": 2, "b": 3}, {"a": 1.5, "b": 2.0}) == 9.0


@test
def total_value_missing_prices_count_as_zero():
    inv = {"a": 2, "unknown": 100, "b": 1}
    prices = {"a": 3.5, "b": 2}
    assert total_value(inv, prices) == 9.0
    assert total_value(inv, {}) == 0
    assert total_value({}, {"a": 99}) == 0


@test
def total_value_returns_float():
    assert isinstance(total_value({"a": 2}, {"a": 3}), float)
    assert isinstance(total_value({}, {}), float)
    assert isinstance(total_value({"x": 1}, {}), float)


@test
def total_value_does_not_mutate_inputs():
    inv = {"a": 2, "b": 1}
    prices = {"a": 3}
    total_value(inv, prices)
    assert inv == {"a": 2, "b": 1}
    assert prices == {"a": 3}


@test
def integration_sequence():
    inv = {}
    add_item(inv, "widget", 10)
    add_item(inv, "widget", 5)
    add_item(inv, "gadget", 2)
    assert inv == {"widget": 15, "gadget": 2}
    assert total_value(inv, {"widget": 2.0}) == 30.0
    remove_item(inv, "widget", 15)
    assert inv == {"gadget": 2}
    assert total_value(inv, {"gadget": 1.25}) == 2.5


def main():
    failed = 0
    for fn in TESTS:
        try:
            fn()
            print(f"PASS {fn.__name__}")
        except Exception as e:
            failed += 1
            print(f"FAIL {fn.__name__}: {type(e).__name__}: {e}")
    print(f"\n{len(TESTS) - failed}/{len(TESTS)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
