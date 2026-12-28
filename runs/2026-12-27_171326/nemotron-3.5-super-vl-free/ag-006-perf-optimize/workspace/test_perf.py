import time
import perf

# Correctness
assert perf.common_elements([1, 2, 3, 2], [2, 3, 4]) == [2, 3]
assert perf.fib(0) == 0
assert perf.fib(1) == 1
assert perf.fib(300) == 22223224462942044552973989346190996720666693909
assert perf.count_pairs([1, 2, 3, 2, 1], 4) == 3  # (1,3)x2, (2,2)x1
assert perf.dedupe_keep_order([3, 1, 2, 1, 3]) == [3, 1, 2]

# Timing
import random
random.seed(0)

a = [random.randint(0, 10**6) for _ in range(200_000)]
b = [random.randint(0, 10**6) for _ in range(200_000)]
t = time.time(); perf.common_elements(a, b); print("common_elements:", time.time() - t)

t = time.time(); perf.fib(300); print("fib(300):", time.time() - t)

nums = [random.randint(0, 10**6) for _ in range(100_000)]
t = time.time(); perf.count_pairs(nums, 10**6); print("count_pairs:", time.time() - t)

items = [random.randint(0, 10**5) for _ in range(200_000)]
t = time.time(); perf.dedupe_keep_order(items); print("dedupe_keep_order:", time.time() - t)

print("ALL OK")