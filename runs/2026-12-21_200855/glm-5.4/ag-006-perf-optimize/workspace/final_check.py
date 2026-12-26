import perf
print([n for n in dir(perf) if not n.startswith('_')])
print(perf.common_elements([1, 2, 3], [3, 4, 1]))
print(perf.fib(10), perf.fib(0), perf.fib(1), perf.fib(300))
print(perf.count_pairs([1, 1, 2, 3], 4))
print(perf.dedupe_keep_order([3, 1, 3, 2, 1]))
