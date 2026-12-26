import random
import time
import perf


def ref_common(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def ref_fib(n):
    if n < 2:
        return n
    return ref_fib(n - 1) + ref_fib(n - 2)


def ref_pairs(nums, target):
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


rng = random.Random(12345)
for _ in range(100):
    a = [rng.randrange(-20, 21) for _ in range(rng.randrange(50))]
    b = [rng.randrange(-20, 21) for _ in range(rng.randrange(50))]
    nums = [rng.randrange(-10, 11) for _ in range(rng.randrange(50))]
    items = [rng.randrange(20) for _ in range(rng.randrange(100))]
    target = rng.randrange(-10, 11)
    assert perf.common_elements(a, b) == ref_common(a, b)
    assert perf.count_pairs(nums, target) == ref_pairs(nums, target)
    assert perf.dedupe_keep_order(items) == ref_dedupe(items)
for n in range(31):
    assert perf.fib(n) == ref_fib(n)
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

large_a = [rng.randrange(1_000_000) for _ in range(200_000)]
large_b = [rng.randrange(1_000_000) for _ in range(200_000)]
large_nums = [rng.randrange(1_000) for _ in range(100_000)]
large_items = [rng.randrange(100_000) for _ in range(200_000)]
for name, call in [
    ("common_elements", lambda: perf.common_elements(large_a, large_b)),
    ("fib(300)", lambda: perf.fib(300)),
    ("count_pairs", lambda: perf.count_pairs(large_nums, 500)),
    ("dedupe_keep_order", lambda: perf.dedupe_keep_order(large_items)),
]:
    start = time.perf_counter()
    call()
    elapsed = time.perf_counter() - start
    print(f"{name}: {elapsed:.6f}s")
    assert elapsed < 2
print("All correctness and timing checks passed.")
