import time
from perf import common_elements, fib, count_pairs, dedupe_keep_order

# Test correctness
assert common_elements([1,2,3,2], [2,3,4]) == [2,3]
assert fib(0) == 0
assert fib(1) == 1
assert fib(10) == 55
assert count_pairs([1,2,3,4,5], 6) == 2  # (1,5) and (2,4)
assert dedupe_keep_order([3,1,3,2,1]) == [3,1,2]

# Test performance
import random

# common_elements: two 200,000-element lists
a = [random.randint(0, 100000) for _ in range(200000)]
b = [random.randint(0, 100000) for _ in range(200000)]
t = time.time()
r = common_elements(a, b)
print(f"common_elements: {time.time()-t:.3f}s, result len={len(r)}")

# fib(300)
t = time.time()
r = fib(300)
print(f"fib(300): {time.time()-t:.6f}s")

# count_pairs: 100,000 elements
nums = [random.randint(0, 1000) for _ in range(100000)]
t = time.time()
r = count_pairs(nums, 1000)
print(f"count_pairs: {time.time()-t:.3f}s, count={r}")

# dedupe_keep_order: 200,000 items
items = [random.randint(0, 100000) for _ in range(200000)]
t = time.time()
r = dedupe_keep_order(items)
print(f"dedupe_keep_order: {time.time()-t:.3f}s, result len={len(r)}")

print("All tests passed!")
