import random, time

import perf

# --- correctness on small random inputs vs brute force ---
random.seed(42)

def brute_common(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)

def brute_fib(n):
    if n < 2:
        return n
    return brute_fib(n-1) + brute_fib(n-2)

def brute_pairs(nums, target):
    c = 0
    for i in range(len(nums)):
        for j in range(i+1, len(nums)):
            if nums[i] + nums[j] == target:
                c += 1
    return c

def brute_dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out

for trial in range(200):
    a = [random.randint(0, 30) for _ in range(random.randint(0, 40))]
    b = [random.randint(0, 30) for _ in range(random.randint(0, 40))]
    assert perf.common_elements(a, b) == brute_common(a, b), (a, b)

    n = random.randint(0, 20)
    assert perf.fib(n) == brute_fib(n), n

    nums = [random.randint(-10, 10) for _ in range(random.randint(0, 30))]
    target = random.randint(-20, 20)
    assert perf.count_pairs(nums, target) == brute_pairs(nums, target), (nums, target)

    items = [random.randint(0, 15) for _ in range(random.randint(0, 50))]
    assert perf.dedupe_keep_order(items) == brute_dedupe(items), items

# specific edge checks
assert perf.common_elements([], [1, 2]) == []
assert perf.common_elements([1, 2], []) == []
assert perf.common_elements([3, 1, 2], [2, 3, 4]) == [2, 3]
assert perf.fib(0) == 0 and perf.fib(1) == 1 and perf.fib(10) == 55
assert perf.count_pairs([1, 2, 3], 3) == 1
assert perf.count_pairs([1, 1, 1], 2) == 3
assert perf.dedupe_keep_order([]) == []
assert perf.dedupe_keep_order([5, 3, 5, 1, 3, 5]) == [5, 3, 1]
print("correctness OK")

# --- timing checks ---
random.seed(1)
a = [random.randint(0, 500000) for _ in range(200000)]
b = [random.randint(0, 500000) for _ in range(200000)]
t = time.perf_counter(); r1 = perf.common_elements(a, b); t = time.perf_counter() - t
print(f"common_elements: {t:.3f}s (len={len(r1)})")
assert t < 2

t = time.perf_counter(); f = perf.fib(300); t = time.perf_counter() - t
print(f"fib(300): {t:.6f}s (digits={len(str(f))})")
assert t < 2
# cross-check fib(300) via fast doubling
def fd(n):
    def fd2(k):
        if k == 0: return (0, 1)
        p, q = fd2(k >> 1)
        c = p * (q * 2 - p)
        d = p * p + q * q
        if k & 1: return (d, c + d)
        return (c, d)
    return fd2(n)[0]
assert f == fd(300)

nums = [random.randint(-100000, 100000) for _ in range(100000)]
target = random.randint(-200000, 200000)
t = time.perf_counter(); r3 = perf.count_pairs(nums, target); t = time.perf_counter() - t
print(f"count_pairs: {t:.3f}s (count={r3})")
assert t < 2
# cross-check with Counter
from collections import Counter
c = Counter(nums)
exp = 0
for x, vx in c.items():
    y = target - x
    if y in c:
        exp += vx * c[y] if y != x else vx * (vx - 1) // 2
exp //= 2
assert r3 == exp

items = [random.randint(0, 300000) for _ in range(200000)]
t = time.perf_counter(); r4 = perf.dedupe_keep_order(items); t = time.perf_counter() - t
print(f"dedupe_keep_order: {t:.3f}s (len={len(r4)})")
assert t < 2

print("ALL TIMING + CORRECTNESS CHECKS PASSED")
