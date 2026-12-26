import random
import time

import perf


# --- reference (original) implementations ---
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


def same(x, y):
    return x == y and type(x) is type(y) and (
        not isinstance(x, list) or [type(i) for i in x] == [type(i) for i in y]
    )


rng = random.Random(12345)

# --- correctness vs. reference on random small inputs ---
for _ in range(3000):
    n, m = rng.randint(0, 30), rng.randint(0, 30)
    a = [rng.randint(-10, 10) for _ in range(n)]
    b = [rng.randint(-10, 10) for _ in range(m)]
    assert same(perf.common_elements(a, b), ref_common(a, b))
    assert same(perf.dedupe_keep_order(a), ref_dedupe(a))
    t = rng.randint(-20, 20)
    assert same(perf.count_pairs(a, t), ref_pairs(a, t))
    fa = [rng.choice([0.1, 0.2, 0.3, 0.7, 1, 2, 0.5]) for _ in range(n)]
    ft = rng.choice([0.3, 0.9, 1.0, 1, 3, 0.8])
    assert same(perf.count_pairs(fa, ft), ref_pairs(fa, ft))
    assert same(perf.common_elements(fa, a), ref_common(fa, a))
    assert same(perf.dedupe_keep_order(fa + a), ref_dedupe(fa + a))

for n in range(-3, 25):
    assert same(perf.fib(n), ref_fib(n)), n
for n in (0.5, 1.5, 2.5, 7.25, True, False):
    assert same(perf.fib(n), ref_fib(n)), n

# edge cases: empty, strings, mixed equal types, unhashables
assert perf.common_elements([], []) == [] and perf.dedupe_keep_order([]) == []
assert perf.count_pairs([], 5) == 0 and perf.count_pairs([5], 5) == 0
s = list("the quick brown fox jumps over the lazy dog")
assert same(perf.dedupe_keep_order(s), ref_dedupe(s))
assert same(perf.common_elements(s, list("hello world")), ref_common(s, list("hello world")))
mixed = [1, 1.0, True, 2, 2.0, 0, False, 0.0]
assert same(perf.dedupe_keep_order(mixed), ref_dedupe(mixed))
assert same(perf.common_elements(mixed, [2.0, True]), ref_common(mixed, [2.0, True]))
unh = [[1], [2], [1], (1,), [2], {1}, frozenset({1}), {1}, "a", "a", {"k": 1}, {"k": 1}]
assert same(perf.dedupe_keep_order(unh), ref_dedupe(unh))
la, lb = [[1], [2], [3], [1]], [[3], [1], [9]]
assert same(perf.common_elements(la, lb), ref_common(la, lb))
src = [3, 1, 3]
perf.dedupe_keep_order(src); perf.common_elements(src, src); perf.count_pairs(src, 4)
assert src == [3, 1, 3]  # inputs not mutated
print("correctness OK")


# --- timing at the stated sizes ---
def timed(label, fn, *args):
    t0 = time.perf_counter()
    r = fn(*args)
    dt = time.perf_counter() - t0
    print(f"{label}: {dt:.4f}s")
    assert dt < 2, label
    return r


a = [rng.randint(0, 400_000) for _ in range(200_000)]
b = [rng.randint(0, 400_000) for _ in range(200_000)]
r = timed("common_elements 200k", perf.common_elements, a, b)
assert r == sorted(set(a) & set(b))

r = timed("fib(300)", perf.fib, 300)
assert r == 222232244629420445529739893461909967206666939096499764990979600

nums = [rng.randint(-1000, 1000) for _ in range(100_000)]
r = timed("count_pairs 100k", perf.count_pairs, nums, 7)
c = {}
for x in nums:
    c[x] = c.get(x, 0) + 1
exp = sum(c[x] * c.get(7 - x, 0) for x in c if x < 7 - x)
assert r == exp, (r, exp)

items = [rng.randint(0, 150_000) for _ in range(200_000)]
r = timed("dedupe 200k", perf.dedupe_keep_order, items)
assert r == list(dict.fromkeys(items))
r = timed("dedupe 200k all-unique", perf.dedupe_keep_order, list(range(200_000)))
assert r == list(range(200_000))
r = timed("common 200k disjoint", perf.common_elements, list(range(200_000)), list(range(200_000, 400_000)))
assert r == []
r = timed("count_pairs 100k all-equal", perf.count_pairs, [1] * 100_000, 2)
assert r == 100_000 * 99_999 // 2
print("timing OK")
