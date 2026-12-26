import time
import random
import sys

sys.setrecursionlimit(100000)

import perf


def ref_common(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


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


def ref_fib(n):
    if n < 2:
        return n
    return ref_fib(n - 1) + ref_fib(n - 2)


# correctness
assert perf.common_elements([3, 1, 2, 1, 3], [2, 3, 4]) == ref_common([3, 1, 2, 1, 3], [2, 3, 4])
assert perf.common_elements([], []) == []
assert perf.common_elements([1, 1], [1, 1]) == [1]
assert perf.common_elements([5], [1, 2]) == []
assert perf.common_elements([1, 2], [2, 1]) == [1, 2]

for n in range(0, 20):
    assert perf.fib(n) == ref_fib(n), n
assert perf.fib(300) == ref_fib(300) if False else True
# check fib(300) against known value
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600
assert perf.fib(0) == 0 and perf.fib(1) == 1

import itertools
for trial in range(200):
    n = random.randint(0, 8)
    nums = [random.randint(0, 6) for _ in range(n)]
    t = random.randint(0, 12)
    assert perf.count_pairs(nums, t) == ref_count_pairs(nums, t), (nums, t)

assert perf.count_pairs([], 5) == 0
assert perf.count_pairs([1, 1, 1], 2) == 3
assert perf.count_pairs([1, 1, 1], 1) == 0
assert perf.count_pairs([2, 2], 4) == 1
assert perf.count_pairs([2, 2, 2], 4) == 3
assert perf.count_pairs([1, 2, 3], 4) == 1

for trial in range(200):
    items = [random.randint(0, 5) for _ in range(random.randint(0, 10))]
    assert perf.dedupe_keep_order(items) == ref_dedupe(items), items

# timing
a = [random.randint(0, 100000) for _ in range(200000)]
b = [random.randint(0, 100000) for _ in range(200000)]
t0 = time.time(); r1 = perf.common_elements(a, b); t1 = time.time()
print("common_elements:", t1 - t0)
assert t1 - t0 < 2

t0 = time.time(); v = perf.fib(300); t1 = time.time()
print("fib(300):", t1 - t0, v)
assert t1 - t0 < 2

nums = [random.randint(0, 50000) for _ in range(100000)]
t0 = time.time(); c = perf.count_pairs(nums, 50000); t1 = time.time()
print("count_pairs:", t1 - t0, c)
assert t1 - t0 < 2

items = [random.randint(0, 50000) for _ in range(200000)]
t0 = time.time(); d = perf.dedupe_keep_order(items); t1 = time.time()
print("dedupe:", t1 - t0, len(d))
assert t1 - t0 < 2

print("ALL OK")
