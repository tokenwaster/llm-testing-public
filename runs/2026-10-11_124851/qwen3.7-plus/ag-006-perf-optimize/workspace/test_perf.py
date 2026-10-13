import time, random
from perf import common_elements, fib, count_pairs, dedupe_keep_order

# Test common_elements
a = [random.randint(0, 1000000) for _ in range(200000)]
b = [random.randint(0, 1000000) for _ in range(200000)]
t = time.time()
result = common_elements(a, b)
print(f'common_elements: {time.time()-t:.3f}s')

# Test fib
t = time.time()
result = fib(300)
print(f'fib(300): {time.time()-t:.6f}s, result={result}')

# Test count_pairs
nums = [random.randint(0, 1000) for _ in range(100000)]
t = time.time()
result = count_pairs(nums, 500)
print(f'count_pairs: {time.time()-t:.3f}s')

# Test dedupe_keep_order
items = [random.randint(0, 100000) for _ in range(200000)]
t = time.time()
result = dedupe_keep_order(items)
print(f'dedupe_keep_order: {time.time()-t:.3f}s')

# Correctness checks
assert common_elements([1,2,3,2], [2,3,4]) == [2,3]
assert fib(0) == 0
assert fib(1) == 1
assert fib(10) == 55
assert count_pairs([1,2,3,4,5], 5) == 2  # (1,4) and (2,3)
assert dedupe_keep_order([3,1,2,1,3,4]) == [3,1,2,4]
print('All correctness checks passed!')
