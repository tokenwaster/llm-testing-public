"""Quick test script to verify inventory.py matches spec."""
import sys
sys.path.insert(0, "")
from inventory import add_item, remove_item, total_value

def test_add_item():
    inv = {}
    # Add new item
    result = add_item(inv, "apples", 5)
    assert result == {"apples": 5}, f"Expected {{'apples': 5}}, got {result}"
    # Accumulate existing item
    result = add_item(inv, "apples", 3)
    assert result == {"apples": 8}, f"Expected {{'apples': 8}}, got {result}"
    # Negative qty raises ValueError
    try:
        add_item(inv, "apples", -1)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
    print("add_item: OK")

def test_remove_item():
    inv = {"apples": 10}
    # Remove known qty
    result = remove_item(inv, "apples", 3)
    assert result == {"apples": 7}, f"Expected {{'apples': 7}}, got {result}"
    # Remove to exactly 0 deletes key
    result = remove_item(inv, "apples", 7)
    assert "apples" not in result, f"Expected key deleted, got {result}"
    # Unknown name raises KeyError
    try:
        remove_item(inv, "oranges", 1)
        assert False, "Should have raised KeyError"
    except KeyError:
        pass
    # Remove more than current qty raises ValueError
    inv = {"apples": 5}
    try:
        remove_item(inv, "apples", 10)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
    print("remove_item: OK")

def test_total_value():
    inv = {"apples": 3, "bananas": 2}
    prices = {"apples": 0.5, "bananas": 0.3}
    # Standard case
    result = total_value(inv, prices)
    assert abs(result - (3*0.5 + 2*0.3)) < 1e-9, f"Expected {3*0.5+2*0.3}, got {result}"
    # Missing item counts as 0
    prices2 = {"apples": 0.5}
    result = total_value(inv, prices2)
    assert result == 3*0.5, f"Expected 3*0.5 (bananas missing counts as 0), got {result}"
    print("total_value: OK")

if __name__ == "__main__":
    test_add_item()
    test_remove_item()
    test_total_value()
    print("\nAll tests passed!")