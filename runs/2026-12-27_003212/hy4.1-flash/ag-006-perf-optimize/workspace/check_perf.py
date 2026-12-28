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


rng = random.Random(42)
for _ in range(150):
    a = [rng.randrange(-20, 20) for _ in range(rng.randrange(0, 40))]
    b = [rng.randrange(-20, 20) for _ in range(rng.randrange(0, 40))]
    assert perf.common_elements(a, b) == ref_common(a, b)
    nums = [rng.randrange(-10, 10) for _ in range(rng.randrange(0, 30))]
    t = rng.randrange(-15, 15)
    assert perf.count_pairs(nums, t) == ref_pairs(nums, t), (nums, t)
    items = [rng.randrange(-10, 10) for _ in range(rng.randrange(0, 40))]
    assert perf.dedupe_keep_order(items) == ref_dedupe(items)

for n in range(0, 21):
    assert perf.fib(n) == ref_fib(n)
assert perf.fib(-5) == -5
assert perf.fib(3.0) == 2.0
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

u1 = [[1], [2], [1], [3]]
u2 = [[2], [3], [4]]
assert perf.common_elements(u1, u2) == ref_common(u1, u2)
assert perf.dedupe_keep_order(u1) == ref_dedupe(u1)

A = [rng.randrange(0, 10**7) for _ in range(200_000)]
B = [rng.randrange(0, 10**7) for _ in range(200_000)]
N = [rng.randrange(-10**9, 10**9) for _ in range(100_000)]
I = [rng.randrange(0, 10**7) for _ in range(200_000)]

for name, fn, args in [
    ("common_elements", perf.common_elements, (A, B)),
    ("fib(300)", perf.fib, (300,)),
    ("count_pairs", perf.count_pairs, (N, 12345)),
    ("dedupe_keep_order", perf.dedupe_keep_order, (I,)),
]:
    t0 = time.perf_counter()
    fn(*args)
    dt = time.perf_counter() - t0
    print(f"{name}: {dt:.4f}s")
    assert dt < 2.0
print("ALL OK")
