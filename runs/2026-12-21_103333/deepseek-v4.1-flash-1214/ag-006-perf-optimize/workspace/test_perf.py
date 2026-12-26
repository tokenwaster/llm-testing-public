import random
import time
from collections import Counter

import perf


# ---- reference (original, slow) implementations -------------------------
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


random.seed(0)

# --- correctness: small randomized cases ---
for _ in range(300):
    a = [random.randint(0, 8) for _ in range(random.randint(0, 12))]
    b = [random.randint(0, 8) for _ in range(random.randint(0, 12))]
    assert perf.common_elements(a, b) == ref_common_elements(a, b), (a, b)

for n in range(0, 18):
    assert perf.fib(n) == ref_fib(n), n

for _ in range(300):
    nums = [random.randint(-4, 4) for _ in range(random.randint(0, 14))]
    t = random.randint(-8, 8)
    assert perf.count_pairs(nums, t) == ref_count_pairs(nums, t), (nums, t)
assert perf.count_pairs([3, 3, 3], 6) == 3
assert perf.count_pairs([], 0) == 0

for _ in range(300):
    items = [random.randint(0, 6) for _ in range(random.randint(0, 14))]
    assert perf.dedupe_keep_order(items) == ref_dedupe(items), items

# strings / mixed hashables
assert perf.common_elements(["b", "a", "b", "c"], ["c", "b"]) == ["b", "c"]
assert perf.dedupe_keep_order(["a", "b", "a", "c"]) == ["a", "b", "c"]
# unhashable fallback
assert perf.dedupe_keep_order([[1], [2], [1], [3]]) == [[1], [2], [3]]
assert perf.common_elements([[1], [2], [1]], [[2], [1]]) == [[1], [2]]

# --- known fib values ---
assert perf.fib(0) == 0
assert perf.fib(1) == 1
assert perf.fib(10) == 55
assert perf.fib(100) == 354224848179261915075

print("correctness: OK")

# --- timing ---
a = [random.randint(0, 200000) for _ in range(200000)]
b = [random.randint(0, 200000) for _ in range(200000)]
cases = [
    ("common_elements", lambda: perf.common_elements(a, b), 2.0),
    ("fib(300)", lambda: perf.fib(300), 2.0),
    ("count_pairs", lambda: perf.count_pairs(a, 123456), 2.0),
    ("dedupe_keep_order", lambda: perf.dedupe_keep_order(a), 2.0),
]
for name, fn, budget in cases:
    t0 = time.perf_counter()
    res = fn()
    dt = time.perf_counter() - t0
    status = "PASS" if dt < budget else "FAIL"
    print(f"{status} {name}: {dt:.4f}s (budget {budget}s)")

print("fib(300) =", perf.fib(300))
