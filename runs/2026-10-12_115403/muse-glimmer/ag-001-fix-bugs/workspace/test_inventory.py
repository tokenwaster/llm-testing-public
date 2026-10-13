from inventory import add_item, remove_item, total_value

def test_add():
    inv = {}
    add_item(inv, 'apple', 3)
    assert inv == {'apple':3}, f"Expected apple 3, got {inv}"
    add_item(inv, 'apple', 2)
    assert inv == {'apple':5}, f"Expected apple 5, got {inv}"
    add_item(inv, 'banana', 4)
    assert inv == {'apple':5,'banana':4}
    try:
        add_item(inv, 'orange', -1)
        assert False, "Should raise ValueError"
    except ValueError:
        pass
    print("add_item ok")

def test_remove():
    inv = {'apple':5,'banana':4}
    remove_item(inv, 'apple', 2)
    assert inv == {'apple':3,'banana':4}
    remove_item(inv, 'banana',4)
    assert inv == {'apple':3}, f"banana should be deleted, got {inv}"
    try:
        remove_item(inv, 'pear',1)
        assert False
    except KeyError:
        pass
    try:
        remove_item(inv, 'apple',10)
        assert False
    except ValueError:
        pass
    print("remove_item ok")

def test_total():
    inv = {'apple':3,'banana':2,'cherry':5}
    prices = {'apple':1.5,'banana':0.5}
    val = total_value(inv, prices)
    # cherry missing -> 0
    expected = 3*1.5 + 2*0.5
    assert abs(val - expected) < 1e-9, f"Expected {expected}, got {val}"
    # ensure returns float
    assert isinstance(val, float), f"Expected float, got {type(val)}"
    print("total_value ok")

if __name__ == "__main__":
    test_add()
    test_remove()
    test_total()
    print("All tests passed")
