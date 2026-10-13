inv = {}
add_item = __import__("inventory").add_item
remove_item = __import__("inventory").remove_item
total_value = __import__("inventory").total_value

add_item(inv, "apple", 2)
add_item(inv, "apple", 3)
assert inv["apple"] == 5, inv

try:
    add_item(inv, "apple", -1)
    raise SystemExit("expected ValueError")
except ValueError:
    pass

remove_item(inv, "apple", 2)
assert inv["apple"] == 3

remove_item(inv, "apple", 3)
assert "apple" not in inv

try:
    remove_item(inv, "missing", 1)
    raise SystemExit("expected KeyError")
except KeyError:
    pass

add_item(inv, "pear", 1)
try:
    remove_item(inv, "pear", 2)
    raise SystemExit("expected ValueError")
except ValueError:
    pass

inv = {"a": 2, "b": 3}
prices = {"a": 1.5}
assert total_value(inv, prices) == 3.0
assert isinstance(total_value(inv, prices), float)
print("ok")
