import pytest
from inventory import add_item, remove_item, total_value


def test_add_item():
    inv = {}
    res = add_item(inv, "apple", 3)
    assert res is inv
    assert inv == {"apple": 3}

    add_item(inv, "apple", 2)
    assert inv == {"apple": 5}

    add_item(inv, "banana", 0)
    assert inv == {"apple": 5, "banana": 0}

    try:
        add_item(inv, "apple", -1)
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_remove_item():
    inv = {"apple": 5, "banana": 2}
    res = remove_item(inv, "apple", 3)
    assert res is inv
    assert inv == {"apple": 2, "banana": 2}

    remove_item(inv, "apple", 2)
    assert inv == {"banana": 2}

    try:
        remove_item(inv, "cherry", 1)
        assert False, "Expected KeyError"
    except KeyError:
        pass

    try:
        remove_item(inv, "banana", 3)
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_total_value():
    inv = {"apple": 3, "banana": 2, "unknown": 5}
    prices = {"apple": 1.5, "banana": 0.5}
    val = total_value(inv, prices)
    assert val == 5.5
    assert isinstance(val, float)

    assert total_value({}, prices) == 0.0
    assert isinstance(total_value({}, prices), float)
    assert total_value({"x": 4}, {}) == 0.0


if __name__ == "__main__":
    test_add_item()
    test_remove_item()
    test_total_value()
    print("All tests passed!")
