import pytest
from inventory import add_item, remove_item, total_value

def test_add_item_accumulating():
    inv = {}
    result = add_item(inv, "apple", 5)
    assert inv == {"apple": 5}

    result = add_item(inv, "apple", 3)
    assert inv["apple"] == 8

def test_add_item_negative_qty():
    inv = {}
    try:
        add_item(inv, "apple", -1)
    except ValueError:
        pass
    else:
        assert False, "Expected ValueError for negative qty"

def test_total_value_missing_price():
    inv = {"a": 2}
    prices = {"a": 10}
    result = total_value(inv, prices)
    assert result == 20

def test_total_value_unknown_price_zero():
    inv = {"b": 5}
    prices = {"a": 1}
    result = total_value(inv, prices)
    assert result == 5
