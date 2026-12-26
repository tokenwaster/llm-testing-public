import inventory as inv

failures = []

def check(label, fn, *args, **kw):
    try:
        result = fn(*args, **kw)
        failures.append((label, "no-raise", result))
    except Exception as e:
        failures.append((label, type(e).__name__, str(e)))

# add_item accumulates
d = {}
inv.add_item(d, "a", 5)
inv.add_item(d, "a", 3)
assert d == {"a": 8}, d
print("add accumulate ok")

# add_item negative raises
try:
    inv.add_item({}, "a", -1)
    print("FAIL add negative")
except ValueError as e:
    print("add negative raises ValueError ok")

# remove_item unknown -> KeyError
try:
    inv.remove_item({}, "ghost", 1)
    print("FAIL remove unknown")
except KeyError:
    print("remove unknown KeyError ok")

# remove more than current -> ValueError
d = {"a": 2}
try:
    inv.remove_item(d, "a", 3)
    print("FAIL remove too much")
except ValueError:
    print("remove too much ValueError ok")

# remove exactly to zero -> key deleted
d = {"a": 5, "b": 3}
inv.remove_item(d, "a", 5)
assert "a" not in d and d == {"b": 3}, d
print("remove to zero ok")

# remove partial keeps key
d = {"a": 5}
inv.remove_item(d, "a", 2)
assert d == {"a": 3}, d
print("remove partial ok")

# total_value missing prices count as 0
d = {"a": 2, "b": 3, "c": 1}
p = {"a": 1.5, "b": 2}
t = inv.total_value(d, p)
assert t == 2*1.5 + 3*2 + 0, t
print("total missing price ok:", t)

# total_value normal
t = inv.total_value({"a": 2}, {"a": 3})
print("total normal:", t, type(t))
