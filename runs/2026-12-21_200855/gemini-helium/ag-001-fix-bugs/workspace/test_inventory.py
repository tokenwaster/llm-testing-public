import inventory


def run_tests():
    # add_item tests
    inv = {}
    assert inventory.add_item(inv, "apple", 3) is inv
    assert inv == {"apple": 3}
    inventory.add_item(inv, "apple", 2)
    assert inv == {"apple": 5}
    inventory.add_item(inv, "banana", 0)
    assert inv == {"apple": 5, "banana": 0}
    try:
        inventory.add_item(inv, "apple", -1)
        assert False, "Expected ValueError for negative qty"
    except ValueError:
        pass

    # remove_item tests
    assert inventory.remove_item(inv, "apple", 2) is inv
    assert inv == {"apple": 3, "banana": 0}
    inventory.remove_item(inv, "apple", 3)
    assert inv == {"banana": 0}
    inventory.remove_item(inv, "banana", 0)
    assert inv == {}
    try:
        inventory.remove_item(inv, "missing", 1)
        assert False, "Expected KeyError for missing item"
    except KeyError:
        pass
    inventory.add_item(inv, "orange", 2)
    try:
        inventory.remove_item(inv, "orange", 3)
        assert False, "Expected ValueError for removing too much"
    except ValueError:
        pass

    # total_value tests
    inventory.add_item(inv, "pear", 4)
    inventory.add_item(inv, "unpriced", 10)
    prices = {"orange": 1.5, "pear": 2.0}
    assert inventory.total_value(inv, prices) == 11.0
    assert inventory.total_value({}, prices) == 0

    print("All tests passed!")


if __name__ == "__main__":
    run_tests()
