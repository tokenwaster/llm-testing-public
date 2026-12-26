import random
import time
import sys
sys.path.insert(0, '.')
import perf

random.seed(1)

a = [random.randint(0, 10**6) for _ in range(200000)]
b = [random.randint(0, 10**6) for _ in range(200000)]
t = time.time()
r = perf.common_elements(a, b)
print("common_elements 200k+200k:", round(time.time() - t, 3), "s, len:", len(r))

t = time.time()
r = perf.fib(300)
print("fib(300):", round(time.time() - t, 3), "s, val:", r)

nums = [random.randint(-1000, 1000) for _ in range(100000)]
t = time.time()
r = perf.count_pairs(nums, 500)
print("count_pairs 100k:", round(time.time() - t, 3), "s, count:", r)

items = [random.randint(0, 10**6) for _ in range(200000)]
t = time.time()
r = perf.dedupe_keep_order(items)
print("dedupe 200k:", round(time.time() - t, 3), "s, len:", len(r))

items = ['item_%d' % random.randint(0, 100000) for _ in range(200000)]
t = time.time()
r = perf.dedupe_keep_order(items)
print("dedupe strings 200k:", round(time.time() - t, 3), "s, len:", len(r))
