import pytest
from inventory import add_item, remove_item, total_value


def test_add_item_accumulates():
    inv = {}
    assert add_item(inv, "a", 3) is inv
    assert inv == {"a": 3}
    add_item(inv, "a", 4)
    add_item(inv, "b", 2)
    assert inv == {"a": 7, "b": 2}
    with pytest.raises(ValueError):
        add_item(inv, "a", -1)
    assert inv == {"a": 7, "b": 2}


def test_remove_item():
    inv = {"a": 5}
    assert remove_item(inv, "a", 2) is inv
    assert inv == {"a": 3}
    with pytest.raises(ValueError):
        remove_item(inv, "a", 4)
    with pytest.raises(KeyError):
        remove_item(inv, "missing", 1)
    remove_item(inv, "a", 3)
    assert inv == {}


def test_total_value():
    assert total_value({"a": 3, "b": 2, "c": 5}, {"a": 1.5, "b": 4}) == 12.5
    assert isinstance(total_value({}, {}), float)
    assert total_value({"x": 10}, {}) == 0
