import importlib, inspect, sys

perf = importlib.import_module("perf")
for name in ("common_elements", "fib", "count_pairs", "dedupe_keep_order"):
    fn = getattr(perf, name)
    print(name, inspect.signature(fn))

# exact spot checks
assert perf.fib(0) == 0 and perf.fib(1) == 1 and perf.fib(10) == 55
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600
assert perf.common_elements([1, 2, 2, 3], [3, 2, 4]) == [2, 3]
assert perf.count_pairs([1, 5, 7, -1, 5], 6) == 3
assert perf.dedupe_keep_order([1, 3, 1, 2, 3]) == [1, 3, 2]
print("module imports cleanly; spot checks OK")
