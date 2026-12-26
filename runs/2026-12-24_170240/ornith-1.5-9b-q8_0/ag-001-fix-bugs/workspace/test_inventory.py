from inventory import add_item, remove_item, total_value

def test_add_accumulates():
    inv = {}
    add_item(inv, "a", 3)
    add_item(inv, "a", 4)
    assert inv == {"a": 7}, inv
    print("add_item accumulates OK")

def test_add_negative_raises():
    try:
        add_item({}, "a", -1)
        assert False, "should have raised"
    except ValueError:
        print("add_item negative raises OK")

def test_remove_unknown_raises_keyerror():
    try:
        remove_item({}, "a", 1)
        assert False, "should have raised"
    except KeyError:
        print("remove_item unknown raises KeyError OK")

def test_remove_over_raises_valueerror():
    inv = {"a": 2}
    try:
        remove_item(inv, "a", 3)
        assert False, "should have raised"
    except ValueError:
        print("remove_item over removes raises ValueError OK")

def test_remove_zero_deletes_key():
    inv = {"a": 5}
    remove_item(inv, "a", 5)
    assert "a" not in inv, inv
    print("remove_item deletes key at zero OK")

def test_total_value_missing_price_is_zero():
    inv = {"a": 2, "b": 3}
    prices = {"a": 10}
    assert total_value(inv, prices) == 20, total_value(inv, prices)
    print("total_value missing price counts as 0 OK")

def test_total_value_basic():
    inv = {"a": 2, "b": 3}
    prices = {"a": 10, "b": 5}
    assert total_value(inv, prices) == 35, total_value(inv, prices)
    print("total_value basic OK")

test_add_accumulates()
test_add_negative_raises()
test_remove_unknown_raises_keyerror()
test_remove_over_raises_valueerror()
test_remove_zero_deletes_key()
test_total_value_missing_price_is_zero()
test_total_value_basic()
print("\nAll tests passed.")
