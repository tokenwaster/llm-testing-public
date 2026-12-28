import time
from perf import common_elements, fib, count_pairs, dedupe_keep_order

# --- common_elements ---
a = list(range(200000))
b = list(range(100000, 300000))
t0 = time.time()
result = common_elements(a, b)
t1 = time.time()
print(f"common_elements: {t1-t0:.3f}s, result len={len(result)}")
# First 10: 100000, 100001, ..., 100009 (sorted)
print(f"first 10: {result[:10]}")

# --- fib ---
t0 = time.time()
result = fib(300)
t1 = time.time()
print(f"fib(300): {t1-t0:.3f}s = {result}")

# --- count_pairs ---
import random
random.seed(0)
nums = [random.randint(0, 99) for _ in range(100000)]
t0 = time.time()
result = count_pairs(nums, 100)
t1 = time.time()
print(f"count_pairs: {t1-t0:.3f}s, result={result}")

# --- dedupe_keep_order ---
items = list(range(200000)) * 2  # each item appears twice
t0 = time.time()
result = dedupe_keep_order(items)
t1 = time.time()
print(f"dedupe_keep_order: {t1-t0:.3f}s, result len={len(result)}")