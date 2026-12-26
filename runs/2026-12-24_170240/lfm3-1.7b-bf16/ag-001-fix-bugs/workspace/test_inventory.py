import inventory

# Test add_item
inv = {}
result = inventory.add_item(inv, 'apple', 5)
assert result == inv, f"add_item: {result} != {inv}"
print("add_item basic:", inv)

# Test add_item with existing key (accumulate)
inv2 = {'apple': 3}
result2 = inventory.add_item(inv2, 'apple', 2)
assert result2 == inv2, f"add_item accumulate: {result2} != {inv2}"
print("add_item accumulate:", inv2)

# Test add_item negative qty raises ValueError
try:
    inventory.add_item(inv, 'banana', -1)
    assert False, "should have raised"
except ValueError as e:
    print("add_item negative qty raises ValueError: OK")

# Test remove_item unknown name raises KeyError
inv3 = {'apple': 5}
try:
    inventory.remove_item(inv3, 'banana', 1)
    assert False, "should have raised"
except KeyError as e:
    print("remove_item unknown name raises KeyError:", e)

# Test remove_item more than current quantity raises ValueError
inv4 = {'apple': 2}
try:
    inventory.remove_item(inv4, 'apple', 5)
    assert False, "should have raised"
except ValueError as e:
    print("remove_item overstock raises ValueError: OK")

# Test remove_item reduces to zero deletes key
inv5 = {'apple': 3}
result5 = inventory.remove_item(inv5, 'apple', 3)
assert 'apple' not in inv5, f"key should be deleted: {inv5}"
print("remove_item to zero deletes key:", inv5)

# Test total_value missing price counts as 0
inv6 = {'apple': 4}
prices = {'banana': 2.0}  # apple not in prices
total = inventory.total_value(inv6, prices)
assert total == 0, f"total_value: {total}"
print("total_value missing price -> 0:", total)

# Test total_value with all prices
inv7 = {'apple': 4}
prices2 = {'apple': 1.5}
total2 = inventory.total_value(inv7, prices2)
assert total2 == 6.0, f"total_value: {total2}"
print("total_value with price:", total2)

# Test total_value empty
inv8 = {}
prices3 = {}
total3 = inventory.total_value(inv8, prices3)
assert total3 == 0, f"total_value empty: {total3}"
print("total_value empty: OK")

print("All tests passed!")
