import perf
import time
import random

# Test correctness
print("=== Correctness Tests ===")

# fib
assert perf.fib(0) == 0
assert perf.fib(1) == 1
assert perf.fib(2) == 1
assert perf.fib(10) == 55
print("fib: OK")

# common_elements
a = [3, 1, 2, 1, 5]
b = [1, 4, 3, 2]
assert perf.common_elements(a, b) == [1, 2, 3], f"got {perf.common_elements(a, b)}"
print("common_elements: OK")

# count_pairs
nums = [1, 2, 3, 4, 5]
assert perf.count_pairs(nums, 6) == 2  # (1,5), (2,4)
print("count_pairs: OK")

# dedupe_keep_order
assert perf.dedupe_keep_order([1, 2, 3, 2, 1, 3]) == [1, 2, 3]
print("dedupe_keep_order: OK")

# Performance tests
print("\n=== Performance Tests ===")

# fib(300)
t0 = time.time()
r = perf.fib(300)
t1 = time.time()
print(f"fib(300): {t1-t0:.3f}s (result digits: {len(str(r))})")

# common_elements on 200k
random.seed(42)
a = [random.randint(0, 10000) for _ in range(200000)]
b = [random.randint(0, 10000) for _ in range(200000)]
t0 = time.time()
r = perf.common_elements(a, b)
t1 = time.time()
print(f"common_elements 200k: {t1-t0:.3f}s (result len: {len(r)})")

# count_pairs on 100k
nums = [random.randint(0, 10000) for _ in range(100000)]
t0 = time.time()
r = perf.count_pairs(nums, 10000)
t1 = time.time()
print(f"count_pairs 100k: {t1-t0:.3f}s (result: {r})")

# dedupe_keep_order on 200k
items = [random.randint(0, 1000) for _ in range(200000)]
t0 = time.time()
r = perf.dedupe_keep_order(items)
t1 = time.time()
print(f"dedupe_keep_order 200k: {t1-t0:.3f}s (result len: {len(r)})")

print("\nAll tests passed!")
