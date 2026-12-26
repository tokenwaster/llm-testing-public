import time, random
from perf import common_elements, fib, count_pairs, dedupe_keep_order

# common_elements
a = random.sample(range(500000), 200000)
b = random.sample(range(500000), 200000)
t = time.time()
res = common_elements(a, b)
print(f'common_elements: {time.time()-t:.3f}s, len={len(res)}')

# fib
t = time.time()
print(f'fib(300) = {fib(300)}, time={time.time()-t:.6f}s')

# count_pairs
nums = [random.randint(0, 1000) for _ in range(100000)]
t = time.time()
print(f'count_pairs: {count_pairs(nums, 500)}, time={time.time()-t:.3f}s')

# dedupe
items = [random.randint(0, 100000) for _ in range(200000)]
t = time.time()
res = dedupe_keep_order(items)
print(f'dedupe: len={len(res)}, time={time.time()-t:.3f}s')
