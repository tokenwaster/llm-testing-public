import perf
print("import ok")
print([n for n in ("common_elements", "fib", "count_pairs", "dedupe_keep_order") if hasattr(perf, n)])
print(perf.common_elements([3, 1, 2, 1], [2, 3, 3]))
print(perf.fib(0), perf.fib(1), perf.fib(10), perf.fib(300) % 10**6)
print(perf.count_pairs([1, 2, 3, 4], 5))
print(perf.dedupe_keep_order(["a", "b", "a", "c"]))
