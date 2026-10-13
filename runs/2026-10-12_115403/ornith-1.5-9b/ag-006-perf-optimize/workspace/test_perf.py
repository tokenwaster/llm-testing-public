import time, random
from perf import common_elements, fib, count_pairs, dedupe_keep_order

# Correctness spot checks
assert common_elements([3,1,2], [2,4,1]) == [1, 2]
assert fib(0) == 0
assert fib(1) == 1
assert fib(2) == 1
assert fib(7) == 13
assert fib(10) == 55
c = count_pairs([1,5,3,2,4,5,3], 6)
assert c == 4, c
d = dedupe_keep_order([3,1,3,2,1,4,3])
assert d == [3,1,2,4], d
print("fib(300) =", fib(300))

# Timing
a = random.sample(range(10**6), 200000)
b = random.sample(range(10**6), 200000)
t = time.perf_counter(); common_elements(a, b); print("common_elements:", round(time.perf_counter()-t, 3))

t = time.perf_counter(); fib(300); print("fib(300):", round(time.perf_counter()-t, 4))

nums = [random.randint(0, 1000) for _ in range(100000)]
t = time.perf_counter(); count_pairs(nums, 1000); print("count_pairs:", round(time.perf_counter()-t, 3))

items = random.sample(range(10**6), 200000)
t = time.perf_counter(); dedupe_keep_order(items); print("dedupe:", round(time.perf_counter()-t, 3))

print("all ok")
