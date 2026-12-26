from inventory import add_item, remove_item, total_value

inv = {}
add_item(inv, 'a', 3)
add_item(inv, 'a', 2)
assert inv == {'a': 5}, inv

try:
    add_item(inv, 'b', -1)
except ValueError:
    pass
else:
    raise AssertionError

remove_item(inv, 'a', 5)
assert inv == {}, inv

try:
    remove_item(inv, 'x', 1)
except KeyError:
    pass
else:
    raise AssertionError

add_item(inv, 'a', 2)
try:
    remove_item(inv, 'a', 5)
except ValueError:
    pass
else:
    raise AssertionError

assert total_value({'a': 2, 'b': 3}, {'a': 10}) == 20
print('ok')
