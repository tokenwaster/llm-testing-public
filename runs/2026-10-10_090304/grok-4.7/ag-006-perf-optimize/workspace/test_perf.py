import time
import random
from collections import Counter
from perf import common_elements, fib, count_pairs, dedupe_keep_order

def brute_pairs(nums, target):
    c = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                c += 1
    return c

rng = random.Random(1)
for n in range(0, 40):
    nums = [rng.randint(-5, 8) for _ in range(n)]
    target = rng.randint(-5, 10)
    got = count_pairs(nums, target)
    exp = brute_pairs(nums, target)
    if got != exp:
        print("mismatch", nums, target, got, exp)
        raise SystemExit(1)
print("pairs brute OK")

assert common_elements([3, 1, 2, 1], [2, 4, 1, 1]) == [1, 2]
assert common_elements([], [1]) == []
assert [fib(i) for i in range(12)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89]
assert fib(300) == 222232244629420445529739893461909967206666939096499764990979600
assert dedupe_keep_order([3, 1, 3, 2, 1, 2]) == [3, 1, 2]
assert dedupe_keep_order([]) == []
assert dedupe_keep_order(["b", "a", "b"]) == ["b", "a"]
print("correctness OK")

rng = random.Random(0)
a = [rng.randint(0, 100000) for _ in range(200000)]
b = [rng.randint(0, 100000) for _ in range(200000)]
t = time.perf_counter()
r = common_elements(a, b)
dt = time.perf_counter() - t
print("common", dt, len(r))
assert dt < 2

t = time.perf_counter()
f = fib(300)
dt = time.perf_counter() - t
print("fib", dt)
assert dt < 2

nums = [rng.randint(0, 1000) for _ in range(100000)]
t = time.perf_counter()
p = count_pairs(nums, 500)
dt = time.perf_counter() - t
print("pairs", p, dt)
assert dt < 2

items = [rng.randint(0, 50000) for _ in range(200000)]
t = time.perf_counter()
d = dedupe_keep_order(items)
dt = time.perf_counter() - t
print("dedupe", len(d), dt)
assert dt < 2
print("all budgets OK")
