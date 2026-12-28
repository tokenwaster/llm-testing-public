def test_add_item():
    from inventory import add_item, remove_item, total_value

    inventory = {}
    inventory = add_item(inventory, "apple", 10)
    inventory = add_item(inventory, "apple", 5)
    assert inventory["apple"] == 15, inventory

    try:
        add_item(inventory, "apple", -1)
        assert False, "expected ValueError"
    except ValueError:
        pass

    assert total_value(inventory, {}) == 0


def test_remove_item():
    from inventory import add_item, remove_item, total_value

    inventory = {"apple": 15}
    inventory = remove_item(inventory, "apple", 5)
    assert inventory["apple"] == 10, inventory

    # remove until 0 then delete key
    inventory = remove_item(inventory, "apple", 10)
    assert "apple" not in inventory, inventory

    # too much for existing item
    inventory = {"apple": 5}
    try:
        remove_item(inventory, "apple", 10)
        assert False, "expected ValueError"
    except ValueError:
        pass

    # unknown name
    try:
        remove_item(inventory, "banana", 5)
        assert False, "expected KeyError"
    except KeyError:
        pass


def test_total_value():
    from inventory import add_item, total_value

    inventory = {}
    inventory = add_item(inventory, "apple", 10)
    assert total_value(inventory, {"apple": 2.0}) == 20.0
    assert total_value(inventory, {}) == 0
    assert total_value(inventory, {"banana": 5}) == 0


if __name__ == "__main__":
    test_add_item()
    test_remove_item()
    test_total_value()
    print("all tests passed")
