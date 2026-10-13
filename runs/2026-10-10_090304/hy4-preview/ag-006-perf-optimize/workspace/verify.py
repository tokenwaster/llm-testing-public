"""Verify the optimized perf.py against the original (slow) implementations
and check it against the stated timing budgets."""
import random
import time
import sys

import perf


# ---------------- original reference implementations ----------------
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


rng = random.Random(1234)
failures = []


def check(name, got, want):
    if got != want:
        failures.append(f"{name}: got {got!r} want {want!r}")


def check_raises(name, fn, args, ref_fn):
    """Both implementations must agree on *how* they fail."""
    try:
        got = ("value", fn(*args))
    except Exception as e:
        got = ("error", type(e))
    try:
        want = ("value", ref_fn(*args))
    except Exception as e:
        want = ("error", type(e))
    if got[0] != want[0] or (got[0] == "value" and got[1] != want[1]) \
            or (got[0] == "error" and got[1] is not want[1]):
        failures.append(f"{name}: got {got!r} want {want!r}")


# ---------------- randomized equivalence tests ----------------
for trial in range(300):
    n = rng.randint(0, 25)
    a = [rng.randint(-5, 40) for _ in range(n)]
    m = rng.randint(0, 25)
    b = [rng.randint(-5, 40) for _ in range(m)]
    check(f"common_elements trial {trial}",
          perf.common_elements(a, b), ref_common_elements(a, b))

for trial in range(300):
    nums = [rng.randint(-10, 30) for _ in range(rng.randint(0, 40))]
    target = rng.randint(-20, 60)
    check(f"count_pairs trial {trial}",
          perf.count_pairs(nums, target), ref_count_pairs(nums, target))

for trial in range(300):
    items = [rng.choice("abcde") for _ in range(rng.randint(0, 40))]
    check(f"dedupe_keep_order trial {trial}",
          perf.dedupe_keep_order(items), ref_dedupe_keep_order(items))

# mutually-orderable mixed numeric types (ints, floats, bools, negatives)
for trial in range(100):
    pool = [1, 1.0, -2, 0, 3.5, True, False, 2]
    a = [rng.choice(pool) for _ in range(rng.randint(0, 20))]
    b = [rng.choice(pool) for _ in range(rng.randint(0, 20))]
    check(f"common mixed {trial}", perf.common_elements(a, b), ref_common_elements(a, b))
    check(f"dedupe mixed {trial}", perf.dedupe_keep_order(a), ref_dedupe_keep_order(a))

# unorderable mixed types: both must raise TypeError
for a, b in ([["s", 1], ["s", 2]], [[1, "s"], ["s"]], [["s"], ["s", 1]]):
    check_raises("common unorderable", perf.common_elements, (a, b), ref_common_elements)

# fib: small n against the reference recursion, plus known big values
for n in range(0, 26):
    check(f"fib({n})", perf.fib(n), ref_fib(n))

known = {
    30: 832040, 50: 12586269025, 90: 2880067194370816120,
    100: 354224848179261915075, 200: 280571172992510140037611932413038677189525,
    300: 222232244629420445529739893461909967206666939096499764990979600,
}
for n, want in known.items():
    check(f"fib({n})", perf.fib(n), want)

# ---------------- edge cases ----------------
check("empty common", perf.common_elements([], []), [])
check("empty common 2", perf.common_elements([1, 2], []), [])
check("dupes common", perf.common_elements([2, 2, 1], [2, 2]), [2])
check("fib 0", perf.fib(0), 0)
check("fib 1", perf.fib(1), 1)
check("fib 2", perf.fib(2), 1)
check("fib 3", perf.fib(3), 2)
check("count_pairs empty", perf.count_pairs([], 5), 0)
check("count_pairs one", perf.count_pairs([5], 10), 0)
check("count_pairs self", perf.count_pairs([5, 5, 5], 10), 3)
check("count_pairs neg", perf.count_pairs([-1, 2, 3], 1), 1)
check("count_pairs zero", perf.count_pairs([0, 0, 0, 0], 0), 6)
check("count_pairs floats", perf.count_pairs([1.5, 2.5, 1.5], 4.0), 2)
check("dedupe empty", perf.dedupe_keep_order([]), [])
check("dedupe order", perf.dedupe_keep_order([3, 1, 3, 2, 1]), [3, 1, 2])
# ints vs bools share hashes/equality -> must match the reference exactly
check("dedupe falsy", perf.dedupe_keep_order([0, None, 0, False, "", None]),
      ref_dedupe_keep_order([0, None, 0, False, "", None]))
check("dedupe bool/int", perf.dedupe_keep_order([1, True, 0, False]),
      ref_dedupe_keep_order([1, True, 0, False]))
check("common bool/int", perf.common_elements([1, True, 0], [True, False]),
      ref_common_elements([1, True, 0], [True, False]))
check("dedupe tuples", perf.dedupe_keep_order(["a", 1, "a", (1, 2), (1, 2)]),
      ref_dedupe_keep_order(["a", 1, "a", (1, 2), (1, 2)]))
# unhashable fallbacks
check("dedupe unhashable", perf.dedupe_keep_order([[1], [1], [2]]),
      ref_dedupe_keep_order([[1], [1], [2]]))
check("dedupe unhashable mid", perf.dedupe_keep_order([1, [1], 1, [2], [1]]),
      ref_dedupe_keep_order([1, [1], 1, [2], [1]]))
check("common unhashable", perf.common_elements([[1], [2]], [[2], [3]]),
      ref_common_elements([[1], [2]], [[2], [3]]))
check("count_pairs unhashable", perf.count_pairs([[1], [2]], 3), 0)
check("count_pairs unhashable 2", perf.count_pairs([[1], [2], [1]], 3),
      ref_count_pairs([[1], [2], [1]], 3))
# generators / arbitrary iterables must work too
check("dedupe generator", perf.dedupe_keep_order(x for x in [1, 2, 1]), [1, 2])
check("count_pairs generator", perf.count_pairs(iter([1, 2, 1]), 3), 2)
check("common generator", perf.common_elements(iter([2, 1, 2]), iter([1, 9])), [1])
# inputs must not be mutated
src = [3, 1, 3]
perf.dedupe_keep_order(src)
check("dedupe no mutation", src, [3, 1, 3])
sa, sb = [1, 2], [2, 3]
perf.common_elements(sa, sb)
check("common no mutation", (sa, sb), ([1, 2], [2, 3]))
sn = [1, 2, 1]
perf.count_pairs(sn, 3)
check("count_pairs no mutation", sn, [1, 2, 1])

# ---------------- timing budgets ----------------
def timeit(fn, *args, budget):
    t0 = time.perf_counter()
    result = fn(*args)
    dt = time.perf_counter() - t0
    status = "PASS" if dt < budget else "FAIL"
    if status == "FAIL":
        failures.append(f"TIMING {fn.__name__}: {dt:.4f}s >= {budget}s")
    print(f"  {fn.__name__:<18} {dt*1000:8.2f} ms   budget {budget}s  [{status}]")
    return result

print("Timing (budget 2s each):")
big_a = [rng.randint(0, 300_000) for _ in range(200_000)]
big_b = [rng.randint(0, 300_000) for _ in range(200_000)]
timeit(perf.common_elements, big_a, big_b, budget=2.0)
timeit(perf.fib, 300, budget=2.0)
big_nums = [rng.randint(0, 50_000) for _ in range(100_000)]
timeit(perf.count_pairs, big_nums, 50_000, budget=2.0)
big_items = [rng.randint(0, 150_000) for _ in range(200_000)]
timeit(perf.dedupe_keep_order, big_items, budget=2.0)

# extra: worst cases
print("Worst-case extras:")
timeit(perf.fib, 50_000, budget=2.0)
timeit(perf.count_pairs, [0] * 200_000, 0, budget=2.0)
timeit(perf.common_elements, list(range(200_000)), list(range(200_000)), budget=2.0)
timeit(perf.dedupe_keep_order, [7] * 200_000, budget=2.0)

if failures:
    print("\nFAILURES:")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("\nAll correctness checks and timing budgets PASSED.")
