import random
import time
import inspect

import perf

# signature / name check
expected = {
    "common_elements": ["a", "b"],
    "fib": ["n"],
    "count_pairs": ["nums", "target"],
    "dedupe_keep_order": ["items"],
}
for name, params in expected.items():
    fn = getattr(perf, name)
    got = list(inspect.signature(fn).parameters)
    assert got == params, (name, got, params)
print("signatures ok")

def ref_common_elements(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)

def ref_count_pairs(nums, target):
    c = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                c += 1
    return c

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

random.seed(99)
for _ in range(500):
    a = [random.randint(-3, 3) for _ in range(random.randint(0, 10))]
    b = [random.randint(-3, 3) for _ in range(random.randint(0, 10))]
    assert perf.common_elements(a, b) == ref_common_elements(a, b), (a, b)
    nums = [random.randint(-3, 3) for _ in range(random.randint(0, 10))]
    t = random.randint(-6, 6)
    assert perf.count_pairs(nums, t) == ref_count_pairs(nums, t), (nums, t)
    items = [random.choice([0, "0", 1, True, None, (1,), 2.0]) for _ in range(random.randint(0, 12))]
    assert perf.dedupe_keep_order(items) == ref_dedupe(items), items
for n in range(0, 26):
    assert perf.fib(n) == ref_fib(n), n
print("edge cases ok")

assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600
print("fib(300) exact value ok")

# stress inputs
A = list(range(200000))
B = list(range(199999, -1, -1))
t = time.perf_counter(); r1 = perf.common_elements(A, B); t1 = time.perf_counter() - t
assert r1 == sorted(A)

t = time.perf_counter(); r2 = perf.fib(300); t2 = time.perf_counter() - t

nums = [random.randint(0, 5) for _ in range(100000)]
t = time.perf_counter(); r3 = perf.count_pairs(nums, 7); t3 = time.perf_counter() - t
# verify against a set-based independent reference on a smaller slice
small = nums[:4000]
assert perf.count_pairs(small, 7) == ref_count_pairs(small, 7)

items = [random.randint(0, 3) for _ in range(200000)]
t = time.perf_counter(); r4 = perf.dedupe_keep_order(items); t4 = time.perf_counter() - t
assert sorted(r4) == [0, 1, 2, 3] and len(r4) == len(set(items))
# first-seen order check on a deterministic case
assert perf.dedupe_keep_order([2, 1, 2, 0, 1, 3, 0]) == [2, 1, 0, 3]

print(f"common_elements: {t1:.4f}s  fib(300): {t2:.6f}s  count_pairs: {t3:.4f}s  dedupe: {t4:.4f}s")
assert max(t1, t2, t3, t4) < 2.0
print("ALL TIMINGS UNDER 2s")
