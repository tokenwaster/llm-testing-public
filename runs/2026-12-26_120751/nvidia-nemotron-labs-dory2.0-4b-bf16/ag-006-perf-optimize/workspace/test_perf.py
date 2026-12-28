import time
from perf import common_elements, fib, count_pairs, dedupe_keep_order

# common_elements on two 200,000-element lists
a = list(range(200000))
b = list(range(100000, 300000))
t0 = time.time()
result = common_elements(a, b)
t1 = time.time()
print(f"common_elements: {t1 - t0:.4f}s (expected {len(result)} elements)")

# fib(300)
t0 = time.time()
result = fib(300)
t1 = time.time()
print(f"fib(300): {t1 - t0:.6f}s")

# count_pairs on 100,000 elements
nums = list(range(100000))
target = 99999
t0 = time.time()
result = count_pairs(nums, target)
t1 = time.time()
print(f"count_pairs: {t1 - t0:.4f}s (result: {result})")

# dedupe_keep_order on 200,000 items
items = list(range(200000)) + list(range(200000))[:100000]
t0 = time.time()
result = dedupe_keep_order(items)
t1 = time.time()
print(f"dedupe_keep_order: {t1 - t0:.4f}s (result length: {len(result)})")