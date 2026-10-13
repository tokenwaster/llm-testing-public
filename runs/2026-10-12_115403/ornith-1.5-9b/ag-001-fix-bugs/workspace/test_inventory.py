from inventory import add_item, remove_item, total_value

passed = 0
failed = 0


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print(f"PASS: {name}")
    else:
        failed += 1
        print(f"FAIL: {name}")


# add_item: accumulates
inv = {}
add_item(inv, "a", 3)
add_item(inv, "a", 4)
check("add_item accumulates", inv == {"a": 7})

# add_item: negative raises
try:
    add_item(inv, "a", -1)
    check("add_item negative raises", False)
except ValueError:
    check("add_item negative raises", True)

# remove_item: unknown name raises KeyError
try:
    remove_item({}, "x", 1)
    check("remove_item unknown raises", False)
except KeyError:
    check("remove_item unknown raises", True)

# remove_item: removing more than available raises ValueError
inv2 = {"a": 5}
try:
    remove_item(inv2, "a", 6)
    check("remove_item over-removal raises", False)
except ValueError:
    check("remove_item over-removal raises", True)

# remove_item: reaches exactly 0 deletes key
inv3 = {"a": 5}
remove_item(inv3, "a", 5)
check("remove_item deletes at 0", "a" not in inv3)

# remove_item: partial removal
inv4 = {"a": 5}
remove_item(inv4, "a", 2)
check("remove_item partial", inv4 == {"a": 3})

# total_value: missing price counts as 0
inv5 = {"a": 2, "b": 3}
prices = {"a": 10}
check("total_value missing price = 0", total_value(inv5, prices) == 20)

# total_value: normal (2*10 + 3*5 = 35)
inv6 = {"a": 2, "b": 3}
prices6 = {"a": 10, "b": 5}
check("total_value normal", total_value(inv6, prices6) == 35)

print(f"\n{passed} passed, {failed} failed")
