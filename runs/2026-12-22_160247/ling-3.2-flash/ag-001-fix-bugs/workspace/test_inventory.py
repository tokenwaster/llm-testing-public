import sys
from inventory import add_item, remove_item, total_value

failures = []


def check(cond, msg):
    if cond:
        print(f"PASS: {msg}")
    else:
        print(f"FAIL: {msg}")
        failures.append(msg)


# --- add_item ---
inv = {}
r = add_item(inv, "apple", 3)
check(r is inv, "add_item returns the same inventory dict")
check(inv == {"apple": 3}, f"add_item adds new item: {inv}")

add_item(inv, "apple", 2)
check(inv == {"apple": 5}, f"add_item accumulates: {inv}")

add_item(inv, "banana", 4)
check(inv == {"apple": 5, "banana": 4}, f"add_item adds second item: {inv}")

add_item(inv, "apple", 0)
check(inv == {"apple": 5, "banana": 4}, f"add_item with qty 0 is a no-op: {inv}")

try:
    add_item(inv, "cherry", -1)
    check(False, "add_item negative qty raises ValueError")
except ValueError:
    check(True, "add_item negative qty raises ValueError")
except Exception as e:
    check(False, f"add_item negative qty raises ValueError (got {type(e).__name__})")

check("cherry" not in inv, "failed add_item did not mutate inventory")

# --- remove_item ---
inv = {"apple": 5, "banana": 4}
r = remove_item(inv, "apple", 2)
check(r is inv, "remove_item returns the same inventory dict")
check(inv == {"apple": 3, "banana": 4}, f"remove_item partial: {inv}")

remove_item(inv, "apple", 3)
check(inv == {"banana": 4}, f"remove_item to exactly 0 deletes key: {inv}")

try:
    remove_item(inv, "apple", 1)
    check(False, "remove_item unknown name raises KeyError")
except KeyError:
    check(True, "remove_item unknown name raises KeyError")
except Exception as e:
    check(False, f"remove_item unknown name raises KeyError (got {type(e).__name__})")

inv = {"apple": 5}
try:
    remove_item(inv, "apple", 6)
    check(False, "remove_item too many raises ValueError")
except ValueError:
    check(True, "remove_item too many raises ValueError")
except Exception as e:
    check(False, f"remove_item too many raises ValueError (got {type(e).__name__})")

check(inv == {"apple": 5}, "failed remove_item did not mutate inventory")

remove_item(inv, "apple", 0)
check(inv == {"apple": 5}, f"remove_item qty 0 keeps key: {inv}")

# --- total_value ---
check(total_value({}, {}) == 0, "total_value empty inventory is 0")
check(total_value({}, {"a": 2}) == 0, "total_value empty inventory with prices is 0")

inv = {"apple": 3, "banana": 2, "cherry": 7}
prices = {"apple": 2.0, "banana": 1.5}
tv = total_value(inv, prices)
check(tv == 3 * 2.0 + 2 * 1.5 + 7 * 0, f"missing prices count as 0: {tv}")
check(isinstance(tv, float), f"total_value returns float (got {type(tv).__name__})")

prices2 = {"apple": 2, "banana": 3, "cherry": 1}
tv2 = total_value({"apple": 3, "banana": 2, "cherry": 7}, prices2)
check(tv2 == 3 * 2 + 2 * 3 + 7 * 1, f"total_value full prices: {tv2}")

inv = {"apple": 0}
check(total_value(inv, {"apple": 5}) == 0, "total_value zero qty contributes 0")

print()
if failures:
    print(f"{len(failures)} FAILURE(S)")
    sys.exit(1)
print("ALL TESTS PASSED")
