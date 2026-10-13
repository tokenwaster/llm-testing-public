import inventory as inv


def test_add_accumulates():
    d = {}
    inv.add_item(d, "apple", 3)
    inv.add_item(d, "apple", 2)
    assert d == {"apple": 5}
    try:
        inv.add_item(d, "apple", -1)
        assert False
    except ValueError:
        pass


def test_remove():
    d = {"apple": 5, "pear": 1}
    inv.remove_item(d, "apple", 2)
    assert d == {"apple": 3, "pear": 1}
    inv.remove_item(d, "pear", 1)
    assert d == {"apple": 3}
    try:
        inv.remove_item(d, "banana", 1)
        assert False
    except KeyError:
        pass
    try:
        inv.remove_item(d, "apple", 10)
        assert False
    except ValueError:
        pass


def test_total_value():
    d = {"apple": 3, "pear": 2, "unknown": 10}
    prices = {"apple": 1.5, "pear": 2.0}
    assert inv.total_value(d, prices) == 3 * 1.5 + 2 * 2.0


if __name__ == "__main__":
    test_add_accumulates()
    test_remove()
    test_total_value()
    print("ok")
