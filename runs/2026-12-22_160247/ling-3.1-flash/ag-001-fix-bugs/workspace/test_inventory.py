import inventory

failures = []

def check(desc, cond):
    if cond:
        print(f"PASS: {desc}")
    else:
        print(f"FAIL: {desc}")
        failures.append(desc)

# --- add_item ---
inv = {}
ret = inventory.add_item(inv, "apple", 5)
check("add_item returns the inventory dict", ret is inv)
check("add_item adds new item", inv == {"apple": 5})

inventory.add_item(inv, "apple", 3)
check("add_item accumulates with existing qty", inv["apple"] == 8)

inventory.add_item(inv, "banana", 0)
check("add_item with qty 0 works", inv["banana"] == 0)

try:
    inventory.add_item(inv, "cherry", -1)
    check("add_item raises ValueError on negative qty", False)
except ValueError:
    check("add_item raises ValueError on negative qty", True)

# --- remove_item ---
inv2 = {"apple": 8, "pear": 4}
inventory.remove_item(inv2, "apple", 3)
check("remove_item subtracts qty", inv2["apple"] == 5)

inventory.remove_item(inv2, "pear", 4)
check("remove_item deletes key at exactly 0", "pear" not in inv2)

try:
    inventory.remove_item(inv2, "mango", 1)
    check("remove_item raises KeyError for unknown name", False)
except KeyError:
    check("remove_item raises KeyError for unknown name", True)

try:
    inventory.remove_item(inv2, "apple", 100)
    check("remove_item raises ValueError when removing too much", False)
except ValueError:
    check("remove_item raises ValueError when removing too much", True)

check("remove_item leaves inventory unchanged after error", inv2 == {"apple": 5})

# --- total_value ---
inv3 = {"apple": 4, "banana": 2, "kiwi": 10}
prices = {"apple": 1.5, "banana": 0.75}  # kiwi missing
val = inventory.total_value(inv3, prices)
check("total_value sums qty*price", abs(val - (4 * 1.5 + 2 * 0.75)) < 1e-9)
check("total_value counts missing prices as 0 (no KeyError)", abs(val - 7.5) < 1e-9)
check("total_value returns a float", isinstance(val, float))

check("total_value of empty inventory is 0.0", inventory.total_value({}, {}) == 0.0)
check("total_value returns float for empty inventory",
      isinstance(inventory.total_value({}, {}), float))

print()
if failures:
    print(f"{len(failures)} FAILURE(S): {failures}")
    raise SystemExit(1)
print("All tests passed.")
