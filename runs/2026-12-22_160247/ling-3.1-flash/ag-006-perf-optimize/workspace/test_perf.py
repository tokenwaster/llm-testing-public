import random
import time
import sys

sys.setrecursionlimit(10000)

import perf

# ---- Reference (original, slow but correct) implementations ----
def ref_common_elements(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)

def ref_fib(n):
    if n < 2:
        return n
    return ref_fib(n - 1) + ref_fib(n - 2)

def ref_count_pairs(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count

def ref_dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out

# ---- Correctness checks ----
random.seed(42)

# common_elements: include duplicates, negatives, mixed order
for trial in range(200):
    a = [random.randint(-50, 50) for _ in range(random.randint(0, 40))]
    b = [random.randint(-50, 50) for _ in range(random.randint(0, 40))]
    assert perf.common_elements(a, b) == ref_common_elements(a, b), (a, b)
print("common_elements: correctness OK")

# fib: compare against reference for small n, and known values for larger
for n in range(0, 25):
    assert perf.fib(n) == ref_fib(n), n
known = {0: 0, 1: 1, 2: 1, 10: 55, 20: 6765, 50: 12586269025,
         100: 354224848179261915075}
for n, v in known.items():
    assert perf.fib(n) == v, (n, perf.fib(n), v)
# consistency: F(n) = F(n-1) + F(n-2) for a range of larger n
prev2, prev1 = perf.fib(200), perf.fib(201)
for n in range(202, 400):
    cur = perf.fib(n)
    assert cur == prev1 + prev2, n
    prev2, prev1 = prev1, cur
print("fib: correctness OK")

# count_pairs: duplicates, negatives, zero target
for trial in range(300):
    nums = [random.randint(-20, 20) for _ in range(random.randint(0, 30))]
    target = random.randint(-40, 40)
    assert perf.count_pairs(nums, target) == ref_count_pairs(nums, target), (nums, target)
print("count_pairs: correctness OK")

# dedupe: mixed types that are hashable, order preservation
for trial in range(200):
    items = [random.randint(-30, 30) for _ in range(random.randint(0, 40))]
    assert perf.dedupe_keep_order(items) == ref_dedupe(items)
items = [3, 1, 2, 3, 1, 4, 2, 5]
assert perf.dedupe_keep_order(items) == [3, 1, 2, 4, 5]
assert perf.dedupe_keep_order([]) == []
print("dedupe_keep_order: correctness OK")

# ---- Timing checks ----
def timeit(fn, *args):
    t0 = time.perf_counter()
    r = fn(*args)
    return time.perf_counter() - t0, r

# common_elements on two 200k-element lists
a = [random.randint(0, 100000) for _ in range(200000)]
b = [random.randint(0, 100000) for _ in range(200000)]
dt, r = timeit(perf.common_elements, a, b)
print(f"common_elements 200k: {dt:.4f}s  (budget < 2s)  result_len={len(r)}")
assert dt < 2.0

# fib(300)
dt, r = timeit(perf.fib, 300)
print(f"fib(300): {dt:.6f}s  (budget < 2s)  digits={len(str(r))}")
assert dt < 2.0

# count_pairs on 100k elements
nums = [random.randint(-1000, 1000) for _ in range(100000)]
dt, r = timeit(perf.count_pairs, nums, 42)
print(f"count_pairs 100k: {dt:.4f}s  (budget < 2s)  result={r}")
assert dt < 2.0

# dedupe on 200k items
items = [random.randint(0, 50000) for _ in range(200000)]
dt, r = timeit(perf.dedupe_keep_order, items)
print(f"dedupe_keep_order 200k: {dt:.4f}s  (budget < 2s)  result_len={len(r)}")
assert dt < 2.0

# ---- Edge cases ----
assert perf.common_elements([], []) == []
assert perf.common_elements([1, 1, 1], [1]) == [1]
assert perf.count_pairs([], 5) == 0
assert perf.count_pairs([1], 5) == 0
assert perf.count_pairs([1, 1], 2) == 1
assert perf.fib(0) == 0 and perf.fib(1) == 1
assert perf.dedupe_keep_order([1, 1, 1]) == [1]
print("\nAll edge cases passed.")
print("ALL TESTS PASSED")
