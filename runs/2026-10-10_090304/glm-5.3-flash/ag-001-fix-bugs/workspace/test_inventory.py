import inventory as inv

failures = []

def check(label, cond):
    if cond:
        print(f"PASS: {label}")
    else:
        print(f"FAIL: {label}")
        failures.append(label)

def raises(exc, fn, *args):
    try:
        fn(*args)
        return False
    except exc:
        return True
    except Exception:
        return False

# --- add_item ---
d = {}
out = inv.add_item(d, "apple", 3)
check("add_item returns the same dict", out is d)
check("add_item sets qty", d.get("apple") == 3)
inv.add_item(d, "apple", 2)
check("add_item accumulates (3+2=5)", d.get("apple") == 5)
inv.add_item(d, "pear", 0)
check("add_item qty=0 allowed", d.get("pear") == 0)
check("add_item negative qty raises ValueError",
      raises(ValueError, inv.add_item, d, "banana", -1))
check("negative add leaves item untouched", "banana" not in d)

# --- remove_item ---
d2 = {"apple": 5, "pear": 1}
check("remove_item reduces qty", inv.remove_item(d2, "apple", 2) == {"apple": 3, "pear": 1})
check("remove all deletes key (exactly 0)", inv.remove_item(d2, "apple", 3) == {"pear": 1})
check("remove unknown name raises KeyError",
      raises(KeyError, inv.remove_item, d2, "kiwi", 1))
check("remove more than stock raises ValueError",
      raises(ValueError, inv.remove_item, d2, "pear", 2))
check("failed removal leaves dict unchanged", d2 == {"pear": 1})
check("remove qty=0 on unknown item still KeyError",
      raises(KeyError, inv.remove_item, d2, "kiwi", 0))

# --- total_value ---
d3 = {"apple": 3, "pear": 2, "unpriced": 10}
val = inv.total_value(d3, {"apple": 2.0, "pear": 1.5})
check("total_value correct sum incl. unpriced=0", abs(val - (6.0 + 3.0)) < 1e-9)
check("total_value returns float", isinstance(val, float))
check("total_value of empty inventory is 0", inv.total_value({}, {"x": 1}) == 0)
check("total_value all prices missing -> 0.0", inv.total_value({"a": 5}, {}) == 0.0)

print()
if failures:
    print(f"{len(failures)} FAILURE(S): {failures}")
    raise SystemExit(1)
print("All tests passed.")
