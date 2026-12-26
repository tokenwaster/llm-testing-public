import random
import time

from perf import common_elements, count_pairs, dedupe_keep_order, fib


def original_common_elements(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def original_count_pairs(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count


def original_dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


rng = random.Random(20250308)
for _ in range(300):
    a = [rng.randrange(-20, 21) for _ in range(rng.randrange(35))]
    b = [rng.randrange(-20, 21) for _ in range(rng.randrange(35))]
    assert common_elements(a, b) == original_common_elements(a, b)

    nums = [rng.randrange(-10, 11) for _ in range(rng.randrange(30))]
    target = rng.randrange(-15, 16)
    assert count_pairs(nums, target) == original_count_pairs(nums, target)

    items = [rng.randrange(15) for _ in range(rng.randrange(40))]
    assert dedupe_keep_order(items) == original_dedupe(items)

for n in range(31):
    expected = original_count_pairs  # Keep this loop easy to inspect.
    def original_fib(k):
        if k < 2:
            return k
        return original_fib(k - 1) + original_fib(k - 2)
    assert fib(n) == original_fib(n)
assert fib(-5) == -5
assert fib(300) == 222232244629420445529739893461909967206666939096499764990979600

# Exercise the equality-based compatibility paths too.
a = [[1], [2], [1], [3]]
b = [[1], [3], [4]]
assert common_elements(a, b) == original_common_elements(a, b)
assert dedupe_keep_order(a) == original_dedupe(a)
assert dedupe_keep_order(x for x in a) == original_dedupe(a)
assert count_pairs(["a", "b", "a"], "ab") == 1

benchmarks = [
    ("common_elements", lambda: common_elements(
        list(range(200_000)), list(range(100_000, 300_000)))),
    ("fib(300)", lambda: fib(300)),
    ("count_pairs", lambda: count_pairs([0] * 100_000, 0)),
    ("dedupe_keep_order", lambda: dedupe_keep_order(
        [i % 50_000 for i in range(200_000)])),
]
for name, call in benchmarks:
    start = time.perf_counter()
    result = call()
    elapsed = time.perf_counter() - start
    assert elapsed < 2, (name, elapsed)
    print(f"{name}: {elapsed:.6f}s")

assert count_pairs([0] * 100_000, 0) == 100_000 * 99_999 // 2
print("All correctness and timing checks passed.")
