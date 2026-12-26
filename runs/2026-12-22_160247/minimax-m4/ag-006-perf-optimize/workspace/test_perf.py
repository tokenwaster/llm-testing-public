"""Correctness + timing checks against the original reference implementations."""
import math
import random
import sys
import time

sys.path.insert(0, ".")
import perf


# ---- reference (original) implementations ---------------------------------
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


def iter_fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


FAILURES = []


def floats_equal(got, expected):
    if math.isnan(got) and math.isnan(expected):
        return True
    return got == expected and math.copysign(1.0, got) == math.copysign(1.0, expected)


def same_list(got, expected):
    if len(got) != len(expected):
        return False
    for g, e in zip(got, expected):
        if isinstance(g, float) or isinstance(e, float):
            if not floats_equal(g, e):
                return False
        elif not (g is e or g == e):
            return False
    return True


def check(name, got, expected):
    if not (got == expected and type(got) is type(expected)):
        FAILURES.append(name)
        print("FAIL", name, "->", repr(got)[:100], "expected", repr(expected)[:100])


def check_list(name, got, expected):
    if type(got) is not list or not same_list(got, expected):
        FAILURES.append(name)
        print("FAIL", name, "->", repr(got)[:100], "expected", repr(expected)[:100])


rng = random.Random(0)
nan = float("nan")

# ---- correctness: common_elements -----------------------------------------
for trial in range(300):
    a = [rng.randrange(-5, 6) for _ in range(rng.randrange(0, 12))]
    b = [rng.randrange(-5, 6) for _ in range(rng.randrange(0, 12))]
    check(f"common_elements[{trial}]", perf.common_elements(a, b),
          ref_common_elements(a, b))

check("common_elements tuples", perf.common_elements((3, 1, 2), (2, 3, 9)), [2, 3])
check("common_elements generators",
      perf.common_elements((x for x in [1, 2]), (x for x in [2, 1])), [1, 2])
check("common_elements strings",
      perf.common_elements(["b", "a", "c"], ["c", "b"]), ["b", "c"])
check("common_elements empty", perf.common_elements([], [1, 2]), [])
check_list("common_elements nan", perf.common_elements([nan, 1], [nan, 1]),
           ref_common_elements([nan, 1], [nan, 1]))
check("common_elements unhashable",
      perf.common_elements([[1], [2], [1]], [[1], [3]]), [[1]])
check_list("common_elements bool/int",
           perf.common_elements([True, 1, 2], [1, True, 3]),
           ref_common_elements([True, 1, 2], [1, True, 3]))
check_list("common_elements mixed numeric",
           perf.common_elements([1, 2.5, 3, 2], [3, 2.5, 1]),
           ref_common_elements([1, 2.5, 3, 2], [3, 2.5, 1]))

# ---- correctness: fib ------------------------------------------------------
for n in range(0, 40):
    check(f"fib({n})", perf.fib(n), ref_fib(n))
for n in [0, 1, 2, 3, 10, 50, 91, 200, 300, 1000, 5000]:
    check(f"fib iter({n})", perf.fib(n), iter_fib(n))
check("fib float input", perf.fib(20.0), iter_fib(20))
check("fib negative", perf.fib(-3), ref_fib(-3))

# ---- correctness: count_pairs ---------------------------------------------
for trial in range(500):
    nums = [rng.randrange(-6, 7) for _ in range(rng.randrange(0, 14))]
    target = rng.randrange(-8, 9)
    check(f"count_pairs[{trial}]", perf.count_pairs(nums, target),
          ref_count_pairs(nums, target))

cases = [
    ([0.1, 0.2, 0.3, 0.2], 0.3),
    ([1, 1.0, True, 2], 2),
    ([True, True, False], 2),
    ([2 ** 70, 2 ** 70, 1], 2 ** 71),
    (["a", "b", "a"], "ab"),
    ([nan, nan, 1, 1], 2),
    ([[1], [2], [1]], [3]),
    ([float("inf"), 1, 1], float("inf")),
    ([1e308, 1e308, 1.0], float("inf")),
    ([0.0, -0.0, 3], 0.0),
    ([(1,), (2,), (1,)], (3,)),
    ([float("inf"), float("-inf")], nan),
]
for nums, target in cases:
    check(f"count_pairs {nums!r}", perf.count_pairs(nums, target),
          ref_count_pairs(nums, target))

vals = [rng.uniform(-3, 3) for _ in range(40)]
check("count_pairs random floats", perf.count_pairs(vals, 0.0),
      ref_count_pairs(vals, 0.0))
for tgt in [0.0, 1.0, -1.5, 2.25, nan]:
    check(f"count_pairs floats tgt={tgt}", perf.count_pairs(vals * 3, tgt),
          ref_count_pairs(vals * 3, tgt))

# float lists whose exact complements exist
half = [i * 0.5 for i in range(-10, 11)]
check("count_pairs halfs", perf.count_pairs(half * 2, 3.5),
      ref_count_pairs(half * 2, 3.5))

check("count_pairs generator", perf.count_pairs((x for x in [1, 2, 3]), 4), 1)
check("count_pairs tuple", perf.count_pairs((1, 2, 3), 4), 1)
check("count_pairs empty", perf.count_pairs([], 0), 0)

# ---- correctness: dedupe ---------------------------------------------------
for trial in range(300):
    items = [rng.randrange(0, 8) for _ in range(rng.randrange(0, 15))]
    check(f"dedupe[{trial}]", perf.dedupe_keep_order(items),
          ref_dedupe_keep_order(items))
check("dedupe strings", perf.dedupe_keep_order(["a", "b", "a", "c", "b"]),
      ["a", "b", "c"])
check("dedupe unhashable", perf.dedupe_keep_order([[1], [2], [1], [3]]),
      [[1], [2], [3]])
check_list("dedupe nan", perf.dedupe_keep_order([nan, nan, 1]),
           ref_dedupe_keep_order([nan, nan, 1]))
check("dedupe generator", perf.dedupe_keep_order(x for x in [1, 1, 2]), [1, 2])
check("dedupe tuple", perf.dedupe_keep_order((1, 2, 1)), [1, 2])
check_list("dedupe mixed", perf.dedupe_keep_order([1, True, 1.0, "1", (1,)]),
           ref_dedupe_keep_order([1, True, 1.0, "1", (1,)]))

# ---- timing ----------------------------------------------------------------
print("\n-- timings (budget 2.0s each) --")
a = [rng.randrange(0, 400_000) for _ in range(200_000)]
b = [rng.randrange(0, 400_000) for _ in range(200_000)]
t = time.perf_counter()
res = perf.common_elements(a, b)
dt = time.perf_counter() - t
print(f"common_elements: {dt:.4f}s ({len(res)} values)")
if dt >= 2.0:
    FAILURES.append("timing common_elements")

t = time.perf_counter()
f = perf.fib(300)
dt = time.perf_counter() - t
print(f"fib(300): {dt:.6f}s -> {f}")
if dt >= 2.0:
    FAILURES.append("timing fib")

nums = [rng.randrange(0, 1000) for _ in range(100_000)]
target = 1000
t = time.perf_counter()
c = perf.count_pairs(nums, target)
dt = time.perf_counter() - t
print(f"count_pairs: {dt:.4f}s -> {c}")
if dt >= 2.0:
    FAILURES.append("timing count_pairs")

items = [rng.randrange(0, 50_000) for _ in range(200_000)]
t = time.perf_counter()
d = perf.dedupe_keep_order(items)
dt = time.perf_counter() - t
print(f"dedupe_keep_order: {dt:.4f}s ({len(d)} unique)")
if dt >= 2.0:
    FAILURES.append("timing dedupe")

extras = [
    ("count_pairs all equal", lambda: perf.count_pairs([5] * 100_000, 10)),
    ("count_pairs all distinct",
     lambda: perf.count_pairs(list(range(100_000)), 100_000)),
    ("count_pairs floats", lambda: perf.count_pairs([0.5] * 100_000, 1.0)),
    ("count_pairs random floats",
     lambda: perf.count_pairs([rng.random() for _ in range(100_000)], 1.0)),
    ("count_pairs int+float mixed",
     lambda: perf.count_pairs([1] * 50_000 + [2.0] * 50_000, 3.0)),
    ("dedupe all distinct", lambda: perf.dedupe_keep_order(list(range(200_000)))),
    ("dedupe all same", lambda: perf.dedupe_keep_order([7] * 200_000)),
    ("common_elements identical",
     lambda: perf.common_elements(list(range(200_000)), list(range(200_000)))),
    ("common_elements disjoint",
     lambda: perf.common_elements(list(range(200_000)), list(range(200_000, 400_000)))),
    ("fib(100000)", lambda: perf.fib(100_000)),
]
for label, fn in extras:
    t = time.perf_counter()
    fn()
    dt = time.perf_counter() - t
    print(f"{label}: {dt:.4f}s")
    if dt >= 2.0:
        FAILURES.append("timing " + label)

if FAILURES:
    print("\nFAILURES:", FAILURES)
    sys.exit(1)
print("\nALL CHECKS PASSED")
