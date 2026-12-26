import random
import sys
import time

sys.setrecursionlimit(10000)

import perf


# ---------------- reference (original, naive) implementations ----------------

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


def ref_dedupe_keep_order(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


random.seed(1234)
failures = 0

# ---- common_elements ----
for trial in range(300):
    la = random.randint(0, 12)
    lb = random.randint(0, 12)
    a = [random.randint(-5, 5) for _ in range(la)]
    b = [random.randint(-5, 5) for _ in range(lb)]
    got, want = perf.common_elements(a, b), ref_common_elements(a, b)
    if got != want:
        failures += 1
        print("common_elements MISMATCH", a, b, got, want)
# edge cases
for a, b in [([], []), ([], [1, 2]), ([1, 2], []), ([1, 1, 1], [1]),
             ([2, 2, 3], [3, 3, 3]), (["b", "a", "b"], ["a", "c"])]:
    got, want = perf.common_elements(a, b), ref_common_elements(a, b)
    if got != want:
        failures += 1
        print("common_elements EDGE MISMATCH", a, b, got, want)
# unhashable fallback
a, b = [[1, 2], [3], [1, 2]], [[1, 2], [4]]
got, want = perf.common_elements(a, b), ref_common_elements(a, b)
if got != want:
    failures += 1
    print("common_elements UNHASHABLE MISMATCH", got, want)

# ---- fib ----
for n in list(range(0, 30)) + [50, 77, 100, 200, 300, 1000, 5000]:
    got = perf.fib(n)
    if n <= 25:
        want = ref_fib(n)
    else:
        want = ref_fib(n - 1) + ref_fib(n - 2) if n <= 26 else None
    if want is not None and got != want:
        failures += 1
        print("fib MISMATCH", n, got, want)
# independent big-number check via matrix / iterative reference
def it_fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
for n in [0, 1, 2, 30, 100, 300, 1000, 10000]:
    if perf.fib(n) != it_fib(n):
        failures += 1
        print("fib ITER MISMATCH", n)
if perf.fib(300) != 222232244629420445529739893461909967206666939096499764990979600:
    failures += 1
    print("fib(300) known value wrong:", perf.fib(300))

# ---- count_pairs ----
for trial in range(300):
    ln = random.randint(0, 14)
    nums = [random.randint(-4, 4) for _ in range(ln)]
    target = random.randint(-8, 8)
    got, want = perf.count_pairs(nums, target), ref_count_pairs(nums, target)
    if got != want:
        failures += 1
        print("count_pairs MISMATCH", nums, target, got, want)
for nums, target in [([], 0), ([5], 10), ([5, 5], 10), ([1, 2, 3], 4),
                     ([0, 0, 0, 0], 0), ([-1, 1, 0], 0), ([1.5, 0.5, 1.0], 2.0)]:
    got, want = perf.count_pairs(nums, target), ref_count_pairs(nums, target)
    if got != want:
        failures += 1
        print("count_pairs EDGE MISMATCH", nums, target, got, want)
# bool/None handling
got, want = perf.count_pairs([True, False, 1, 0], 1), ref_count_pairs([True, False, 1, 0], 1)
if got != want:
    failures += 1
    print("count_pairs BOOL MISMATCH", got, want)
# unhashable fallback
nums = [[1], [2], [1]]
got, want = perf.count_pairs(nums, [1, 1] if False else 3) , ref_count_pairs(nums, 3)
if got != want:
    failures += 1
    print("count_pairs UNHASHABLE MISMATCH", got, want)

# ---- dedupe_keep_order ----
for trial in range(300):
    ln = random.randint(0, 15)
    items = [random.choice([1, "1", 2, "a", "b", None, True, (1, 2), 2.5])
             for _ in range(ln)]
    got, want = perf.dedupe_keep_order(items), ref_dedupe_keep_order(items)
    if got != want:
        failures += 1
        print("dedupe MISMATCH", items, got, want)
for items in [[], [1, 1, 1], [3, 1, 2, 1, 3], ["a", "b", "a"], [None, None]]:
    got, want = perf.dedupe_keep_order(items), ref_dedupe_keep_order(items)
    if got != want:
        failures += 1
        print("dedupe EDGE MISMATCH", items, got, want)
# unhashable fallback
items = [[1], [2], [1], [3], [2]]
got, want = perf.dedupe_keep_order(items), ref_dedupe_keep_order(items)
if got != want:
    failures += 1
    print("dedupe UNHASHABLE MISMATCH", got, want)

print("correctness failures:", failures)

# ---------------- timing ----------------
t = time.perf_counter(); perf.common_elements(list(range(200000)), list(range(0, 400000, 2))); t1 = time.perf_counter() - t
t = time.perf_counter(); perf.fib(300); t2 = time.perf_counter() - t
t = time.perf_counter(); perf.count_pairs([random.randint(0, 100000) for _ in range(100000)], 12345); t3 = time.perf_counter() - t
t = time.perf_counter(); perf.dedupe_keep_order([random.randint(0, 1000) for _ in range(200000)]); t4 = time.perf_counter() - t
print(f"common_elements: {t1:.4f}s   fib(300): {t2:.6f}s   count_pairs: {t3:.4f}s   dedupe: {t4:.4f}s")
print("ALL UNDER 2s:", max(t1, t2, t3, t4) < 2.0)

# import check
import importlib, subprocess
r = subprocess.run([sys.executable, "-c", "import perf; print('import ok')"], capture_output=True, text=True)
print(r.stdout.strip(), r.stderr.strip())
