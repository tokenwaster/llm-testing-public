from inventory import add_item, remove_item, total_value

failures = []


def check(label, fn):
    try:
        fn()
        print("PASS", label)
    except AssertionError as e:
        failures.append(label)
        print("FAIL", label, "->", e)
    except Exception as e:
        failures.append(label)
        print("ERROR", label, "->", type(e).__name__, e)


def eq(a, b, label=""):
    assert a == b, f"{label} expected {b!r}, got {a!r}"


# --- add_item ---
def t_add_to_empty():
    eq(add_item({}, "apple", 3), {"apple": 3})


check("add to empty", t_add_to_empty)


def t_add_accumulates():
    inv = {"apple": 3}
    add_item(inv, "apple", 4)
    eq(inv, {"apple": 7})


check("add accumulates", t_add_accumulates)


def t_add_returns_same_dict():
    inv = {}
    assert add_item(inv, "x", 1) is inv


check("add returns inventory", t_add_returns_same_dict)


def t_add_zero():
    inv = {"a": 2}
    add_item(inv, "a", 0)
    eq(inv, {"a": 2})


check("add zero keeps", t_add_zero)


def t_add_negative():
    try:
        add_item({}, "a", -1)
    except ValueError:
        return
    raise AssertionError("expected ValueError for negative qty")


check("add negative raises", t_add_negative)


def t_add_negative_does_not_mutate():
    inv = {"a": 5}
    try:
        add_item(inv, "a", -2)
    except ValueError:
        pass
    eq(inv, {"a": 5})


check("add negative no mutation", t_add_negative_does_not_mutate)

# --- remove_item ---


def t_remove_partial():
    inv = {"a": 5}
    eq(remove_item(inv, "a", 2), {"a": 3})


check("remove partial", t_remove_partial)


def t_remove_exact_deletes_key():
    inv = {"a": 5, "b": 1}
    remove_item(inv, "a", 5)
    eq(inv, {"b": 1})
    assert "a" not in inv


check("remove exact deletes key", t_remove_exact_deletes_key)


def t_remove_unknown():
    try:
        remove_item({}, "ghost", 1)
    except KeyError:
        return
    raise AssertionError("expected KeyError for unknown name")


check("remove unknown raises KeyError", t_remove_unknown)


def t_remove_too_many():
    inv = {"a": 2}
    try:
        remove_item(inv, "a", 3)
    except ValueError:
        eq(inv, {"a": 2})
        return
    raise AssertionError("expected ValueError when removing too many")


check("remove too many raises", t_remove_too_many)


def t_remove_returns_same_dict():
    inv = {"a": 5}
    assert remove_item(inv, "a", 1) is inv


check("remove returns inventory", t_remove_returns_same_dict)

# --- total_value ---


def t_total_basic():
    eq(total_value({"a": 2, "b": 3}, {"a": 1.5, "b": 2}), 9.0)


check("total basic", t_total_basic)


def t_total_missing_price():
    eq(total_value({"a": 2, "b": 3}, {"a": 1.5}), 3.0)


check("total missing price is 0", t_total_missing_price)


def t_total_empty():
    eq(total_value({}, {}), 0)


check("total empty", t_total_empty)


def t_total_is_float():
    v = total_value({"a": 2}, {"a": 3})
    assert isinstance(v, float), type(v)


check("total returns float", t_total_is_float)

print()
print("FAILURES:", failures if failures else "none")
raise SystemExit(1 if failures else 0)
