import random
import time
import perf

# Correctness tests against reference implementations
def ref_common_elements(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)

def ref_fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

def ref_count_pairs(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count

def ref_dedupe_keep_order(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out

# Edge cases
assert perf.common_elements([], []) == []
assert perf.common_elements([1, 2, 2, 3], [2, 2, 4, 3]) == [2, 3]
assert perf.common_elements([3, 1, 2], [2, 3, 1]) == [1, 2, 3]
assert perf.fib(0) == 0
assert perf.fib(1) == 1
assert perf.fib(2) == 1
assert perf.fib(10) == 55
assert perf.fib(20) == 6765
assert perf.count_pairs([], 5) == 0
assert perf.count_pairs([5], 10) == 0
assert perf.count_pairs([5, 5, 5], 10) == 3
assert perf.count_pairs([1, 2, 3, 2, 1], 4) == ref_count_pairs([1, 2, 3, 2, 1], 4)
assert perf.dedupe_keep_order([]) == []
assert perf.dedupe_keep_order([3, 1, 2, 1, 3, 4]) == [3, 1, 2, 4]
assert perf.dedupe_keep_order(["b", "a", "b", "c", "a"]) == ["b", "a", "c"]

# Randomized correctness tests
rng = random.Random(42)
for _ in range(20):
    a = [rng.randint(-20, 20) for _ in range(50)]
    b = [rng.randint(-20, 20) for _ in range(50)]
    assert perf.common_elements(a, b) == ref_common_elements(a, b)
    assert perf.dedupe_keep_order(a) == ref_dedupe_keep_order(a)
    target = rng.randint(-30, 30)
    assert perf.count_pairs(a, target) == ref_count_pairs(a, target)

# Exact large fib check
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

# Performance benchmarks
t0 = time.perf_counter()
a_big = [rng.randint(0, 300_000) for _ in range(200_000)]
b_big = [rng.randint(0, 300_000) for _ in range(200_000)]
t1 = time.perf_counter()
res = perf.common_elements(a_big, b_big)
t2 = time.perf_counter()
print(f"common_elements(200k, 200k): {t2 - t1:.4f}s (len={len(res)})")
assert t2 - t1 < 2.0

t1 = time.perf_counter()
f300 = perf.fib(300)
t2 = time.perf_counter()
print(f"fib(300): {t2 - t1:.6f}s")
assert t2 - t1 < 2.0

nums_big = [rng.randint(-50_000, 50_000) for _ in range(100_000)]
t1 = time.perf_counter()
pairs = perf.count_pairs(nums_big, 1234)
t2 = time.perf_counter()
print(f"count_pairs(100k): {t2 - t1:.4f}s (pairs={pairs})")
assert t2 - t1 < 2.0

t1 = time.perf_counter()
deduped = perf.dedupe_keep_order(a_big)
t2 = time.perf_counter()
print(f"dedupe_keep_order(200k): {t2 - t1:.4f}s (len={len(deduped)})")
assert t2 - t1 < 2.0

print("ALL TESTS AND BENCHMARKS PASSED")
