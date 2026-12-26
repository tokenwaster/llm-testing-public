from inventory import add_item, remove_item, total_value

def test():
    # Test add_item accumulation
    inv = {"apple": 10}
    add_item(inv, "apple", 5)
    assert inv["apple"] == 15, f"Expected 15, got {inv['apple']}"
    
    try:
        add_item(inv, "banana", -1)
    except ValueError:
        pass
    else:
        assert False, "Should have raised ValueError for negative qty in add_item"

    # Test remove_item
    inv = {"apple": 10}
    remove_item(inv, "apple", 5)
    assert inv["apple"] == 5
    remove_item(inv, "apple", 5)
    assert "apple" not in inv
    
    try:
        remove_item(inv, "orange", 1)
    except KeyError:
        pass
    else:
        assert False, "Should have raised KeyError for missing name in remove_item"
        
    try:
        remove_item(inv, "banana", 5)
    except KeyError:
        pass
    else:
        assert False, "Should have raised KeyError for missing name in remove_item"

    inv = {"apple": 10}
    try:
        remove_item(inv, "apple", 11)
    except ValueError:
        pass
    else:
        assert False, "Should have raised ValueError for removing more than available"

    # Test total_value
    inv = {"apple": 10, "banana": 5}
    prices = {"apple": 1.0}
    # banana is missing from prices, should count as 0
    val = total_value(inv, prices)
    assert val == 10.0, f"Expected 10.0, got {val}"
    
    print("All tests passed!")

if __name__ == "__main__":
    test()
