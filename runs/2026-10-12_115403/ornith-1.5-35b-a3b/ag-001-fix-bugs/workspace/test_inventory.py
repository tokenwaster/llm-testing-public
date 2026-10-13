from inventory import add_item, remove_item, total_value


def test_add_accumulates():
    inv = {}
    add_item(inv, "apple", 3)
    add_item(inv, "apple", 5)
    assert inv["apple"] == 8, inv
    print("add accumulates OK")


def test_remove_basic():
    inv = {"apple": 10}
    remove_item(inv, "apple", 4)
    assert inv == {"apple": 6}, inv
    print("remove basic OK")


def test_remove_zero_deletes_key():
    inv = {"apple": 3}
    remove_item(inv, "apple", 3)
    assert "apple" not in inv, inv
    print("remove zero deletes key OK")


def test_remove_unknown_raises_keyerror():
    inv = {}
    try:
        remove_item(inv, "banana", 1)
    except KeyError:
        print("remove unknown raises KeyError OK")
    else:
        raise AssertionError("expected KeyError")


def test_remove_too_many_raises_valueerror():
    inv = {"apple": 2}
    try:
        remove_item(inv, "apple", 5)
    except ValueError:
        print("remove too many raises ValueError OK")
    else:
        raise AssertionError("expected ValueError")


def test_total_value_missing_price_counts_zero():
    inv = {"apple": 2, "mystery": 4}
    prices = {"apple": 3}
    assert total_value(inv, prices) == 6, total_value(inv, prices)
    print("total_value missing price counts zero OK")


if __name__ == "__main__":
    test_add_accumulates()
    test_remove_basic()
    test_remove_zero_deletes_key()
    test_remove_unknown_raises_keyerror()
    test_remove_too_many_raises_valueerror()
    test_total_value_missing_price_counts_zero()
    print("ALL TESTS PASSED")
