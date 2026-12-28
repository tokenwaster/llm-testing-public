import pytest
from inventory import add_item, remove_item, total_value


def test_add_accumulates():
    inv = {}
    assert add_item(inv, "apple", 5) is inv
    add_item(inv, "apple", 3)
    assert inv == {"apple": 8}


def test_add_negative():
    with pytest.raises(ValueError):
        add_item({}, "apple", -1)


def test_remove_basic():
    inv = {"apple": 5}
    assert remove_item(inv, "apple", 2) is inv
    assert inv == {"apple": 3}
    remove_item(inv, "apple", 3)
    assert inv == {}


def test_remove_unknown():
    with pytest.raises(KeyError):
        remove_item({}, "apple", 1)


def test_remove_too_many():
    with pytest.raises(ValueError):
        remove_item({"apple": 2}, "apple", 3)


def test_total_value():
    assert total_value({"apple": 2, "pear": 3}, {"apple": 1.5, "pear": 2.0}) == pytest.approx(9.0)


def test_total_value_missing_price():
    assert total_value({"apple": 2, "pear": 3}, {"apple": 1.5}) == pytest.approx(3.0)


def test_total_value_empty():
    assert total_value({}, {}) == 0
