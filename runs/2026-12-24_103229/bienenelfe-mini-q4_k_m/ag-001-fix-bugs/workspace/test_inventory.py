import inventory


def test_add_item():
    inv = {}
    result = inventory.add_item(inv, "a", 5)
    assert result == {"a": 5}
    result = inventory.add_item(inv, "a", 3)
    assert result == {"a": 8}, result


def test_remove_item():
    inv = {"a": 5}
    inventory.remove_item(inv, "a", 5)
    assert inv == {}

    inv = {"a": 5}
    try:
        inventory.remove_item(inv, "b", 5)
        raise AssertionError("KeyError expected")
    except KeyError:
        pass

    inv = {"a": 5}
    try:
        inventory.remove_item(inv, "a", 10)
        raise AssertionError("ValueError expected")
    except ValueError:
        pass


def test_total_value():
    inv = {"a": 5, "b": 10}
    assert inventory.total_value(inv, {"a": 1.0, "b": 2.0}) == 5 * 1.0 + 10 * 2.0
    inv = {"a": 5}
    assert inventory.total_value(inv, {}) == 0


if __name__ == "__main__":
    test_add_item()
    test_remove_item()
    test_total_value()
    print("all tests passed")
