import random
import time
import perf

# Correctness checks
assert perf.common_elements([3, 1, 2, 3], [2, 3, 4]) == [2, 3]
assert perf.common_elements([], [1]) == []
assert perf.common_elements([1, 1], [1]) == [1]

assert [perf.fib(i) for i in range(10)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

assert perf.count_pairs([1, 2, 3, 4], 5) == 2
assert perf.count_pairs([1, 1, 1], 2) == 3
assert perf.count_pairs([], 0) == 0
assert perf.count_pairs([1], 2) == 0

assert perf.dedupe_keep_order([3, 1, 2, 1, 3, 4]) == [3, 1, 2, 4]
assert perf.dedupe_keep_order([]) == []
assert perf.dedupe_keep_order([1, 1]) == [1]

# Timing checks
a = [random.randint(0, 10**6) for _ in range(200_000)]
b = [random.randint(0, 10**6) for _ in range(200_000)]
t = time.perf_counter()
perf.common_elements(a, b)
print("common_elements:", round(time.perf_counter() - t, 3), "s")

t = time.perf_counter()
perf.fib(300)
print("fib(300):", round(time.perf_counter() - t, 5), "s")

nums = [random.randint(0, 10**5) for _ in range(100_000)]
target = random.randint(0, 2 * 10**5)
t = time.perf_counter()
perf.count_pairs(nums, target)
print("count_pairs:", round(time.perf_counter() - t, 3), "s")

items = [random.randint(0, 10**6) for _ in range(200_000)]
t = time.perf_counter()
perf.dedupe_keep_order(items)
print("dedupe_keep_order:", round(time.perf_counter() - t, 3), "s")

print("All OK")
