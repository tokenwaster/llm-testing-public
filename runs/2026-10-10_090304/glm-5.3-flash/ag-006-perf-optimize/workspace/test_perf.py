"""Verify optimized perf.py matches the original (slow) implementations exactly."""
import collections
import random
import time

import perf  # optimized


# --- original (slow) reference implementations, verbatim from the task ---

def o_common_elements(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def o_fib_small(n):
    """Naive recursive reference — only cheap to run for small n."""
    if n < 2:
        return n
    return o_fib_small(n - 1) + o_fib_small(n - 2)


def fib_iter(n):
    """Independent iterative reference for large n."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def o_count_pairs(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count


def o_dedupe_keep_order(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


# --- correctness checks on small random inputs vs. originals ---

random.seed(0)
ok = True

for _ in range(200):
    a = [random.randint(-20, 20) for _ in range(random.randint(0, 40))]
    b = [random.randint(-20, 20) for _ in range(random.randint(0, 40))]
    if perf.common_elements(a, b) != o_common_elements(a, b):
        ok = False
        print("common_elements MISMATCH", a, b)

# vs. naive reference where it's cheap
for n in range(0, 26):
    if perf.fib(n) != o_fib_small(n):
        ok = False
        print("fib MISMATCH (naive)", n, perf.fib(n), o_fib_small(n))
# vs. independent iterative reference for larger n
for n in [0, 1, 2, 10, 50, 100, 200, 300, 1000, 5000]:
    if perf.fib(n) != fib_iter(n):
        ok = False
        print("fib MISMATCH (iter)", n)

for _ in range(200):
    nums = [random.randint(-5, 5) for _ in range(random.randint(0, 60))]
    target = random.randint(-10, 10)
    if perf.count_pairs(nums, target) != o_count_pairs(nums, target):
        ok = False
        print("count_pairs MISMATCH", nums, target)

for _ in range(200):
    items = [random.randint(-15, 15) for _ in range(random.randint(0, 50))]
    if perf.dedupe_keep_order(items) != o_dedupe_keep_order(items):
        ok = False
        print("dedupe MISMATCH", items)

# string cases
for _ in range(50):
    items = [random.choice("abcdefgh") for _ in range(30)]
    if perf.dedupe_keep_order(items) != o_dedupe_keep_order(items):
        ok = False
        print("dedupe(str) MISMATCH", items)
    a = [random.choice("abcdef") for _ in range(20)]
    b = [random.choice("abcdef") for _ in range(20)]
    if perf.common_elements(a, b) != o_common_elements(a, b):
        ok = False
        print("common(str) MISMATCH", a, b)

# empty / trivial / exact expected values
assert perf.common_elements([], []) == []
assert perf.count_pairs([], 5) == 0
assert perf.count_pairs([5, 5], 10) == 1
assert perf.dedupe_keep_order([]) == []
assert perf.dedupe_keep_order([1, 2, 2, 3, 1, 4]) == [1, 2, 3, 4]
assert perf.common_elements([3, 1, 2, 3], [3, 2, 2]) == [2, 3]
assert perf.fib(0) == 0 and perf.fib(1) == 1 and perf.fib(2) == 1
assert perf.fib(10) == 55
assert perf.fib(300) == fib_iter(300)
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

print("correctness (small):", "OK" if ok else "FAILED")


# --- timing checks against the stated budgets ---

def timed(fn, *args):
    t0 = time.perf_counter()
    r = fn(*args)
    return r, time.perf_counter() - t0


random.seed(1)
A = [random.randint(-10**6, 10**6) for _ in range(200_000)]
B = [random.randint(-10**6, 10**6) for _ in range(200_000)]
_, t = timed(perf.common_elements, A, B)
print(f"common_elements 200k: {t:.4f}s (budget 2s) {'PASS' if t < 2 else 'FAIL'}")

_, t = timed(perf.fib, 300)
print(f"fib(300): {t:.6f}s (budget 2s) {'PASS' if t < 2 else 'FAIL'}")

random.seed(2)
N = [random.randint(-10**3, 10**3) for _ in range(100_000)]
_, t = timed(perf.count_pairs, N, 42)
print(f"count_pairs 100k: {t:.4f}s (budget 2s) {'PASS' if t < 2 else 'FAIL'}")

random.seed(3)
I = [random.randint(-10**5, 10**5) for _ in range(200_000)]
_, t = timed(perf.dedupe_keep_order, I)
print(f"dedupe_keep_order 200k: {t:.4f}s (budget 2s) {'PASS' if t < 2 else 'FAIL'}")

# spot-check big-input results against sane independent references
assert perf.common_elements(A, B) == sorted(set(A) & set(B))

c = collections.Counter(N)
ref = 0  # pairs i<j with nums[i]+nums[j]==42, counted combinatorially
for x, k in c.items():
    y = 42 - x
    if x < y:
        ref += k * c.get(y, 0)
    elif x == y:
        ref += k * (k - 1) // 2
assert perf.count_pairs(N, 42) == ref, (perf.count_pairs(N, 42), ref)

d = set()
ref_d = []
for x in I:
    if x not in d:
        d.add(x)
        ref_d.append(x)
assert perf.dedupe_keep_order(I) == ref_d

# brute-force cross-check on a manageable slice of the big input
small = N[:2000]
assert perf.count_pairs(small, 42) == o_count_pairs(small, 42)
assert perf.common_elements(A[:2000], B[:2000]) == o_common_elements(A[:2000], B[:2000])
assert perf.dedupe_keep_order(I[:2000]) == o_dedupe_keep_order(I[:2000])

print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
