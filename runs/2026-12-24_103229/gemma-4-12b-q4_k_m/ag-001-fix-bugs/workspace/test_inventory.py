from inventory import add_item, remove_item, total_value

def test_add_item():
    inv = {}
    # Test normal add
    add_item(inv, "apple", 10)
    assert inv["apple"] == 10
    
    # Test accumulation
    add_item(inv, "apple", 5)
    assert inv["apple"] == 15
    
    # Test negative qty
    try:
        add_item(inv, "banana", -1)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass

def test_remove_item():
    inv = {"apple": 10, "orange": 5}
    
    # Test normal remove
    remove_item(inv, "apple", 4)
    assert inv["apple"] == 6
    
    # Test remove to zero
    remove_item(inv, "orange", 5)
    assert "orange" not in inv
    
    # Test unknown name
    try:
        remove_item(inv, "grape", 1)
        assert False, "Should have raised KeyError"
    except KeyError:
        pass
        
    # Test removing more than available
    try:
        remove_item(inv, "apple", 10)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass

def test_total_value():
    inv = {"apple": 10, "banana": 5}
    prices = {"apple": 1.0} # banana is missing
    
    # Banana missing from prices should count as 0
    val = total_value(inv, prices)
    assert val == 10.0  # 10 * 1.0 + 5 * 0

if __name__ == "__main__":
    test_add_item()
    test_remove_item()
    test_total_value()
    print("All tests passed!")
