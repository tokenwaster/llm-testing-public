import perf
import time

# Correctness tests
assert perf.common_elements([1, 2, 3, 4], [3, 4, 5, 6]) == [3, 4]
assert perf.common_elements([1, 2, 2, 3], [2, 2, 4]) == [2]
assert perf.common_elements([], [1, 2]) == []
assert perf.common_elements([1, 2], []) == []

assert perf.fib(0) == 0
assert perf.fib(1) == 1
assert perf.fib(2) == 1
assert perf.fib(10) == 55
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

# count_pairs
assert perf.count_pairs([1, 2, 3, 4, 5], 6) == 2  # (1,5), (2,4)
assert perf.count_pairs([1, 1, 1], 2) == 3  # all pairs
assert perf.count_pairs([], 5) == 0
assert perf.count_pairs([3, 3], 6) == 1

# dedupe
assert perf.dedupe_keep_order([1, 2, 1, 3, 2, 4]) == [1, 2, 3, 4]
assert perf.dedupe_keep_order([]) == []
assert perf.dedupe_keep_order([1, 1, 1]) == [1]

print("All correctness tests passed!")

# Timing tests
a = list(range(200000))
b = list(range(100000, 300000))
t0 = time.time()
perf.common_elements(a, b)
print(f"common_elements: {time.time() - t0:.3f}s")

t0 = time.time()
perf.fib(300)
print(f"fib(300): {time.time() - t0:.3f}s")

nums = [i for i in range(100000)]
t0 = time.time()
perf.count_pairs(nums, 100000)
print(f"count_pairs: {time.time() - t0:.3f}s")

items = list(range(200000)) + list(range(200000))
t0 = time.time()
perf.dedupe_keep_order(items)
print(f"dedupe_keep_order: {time.time() - t0:.3f}s")

print("All timing tests passed!")