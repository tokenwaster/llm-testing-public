import random, time, sys
sys.setrecursionlimit(100000)
import perf

# ---------- reference (original, slow) implementations ----------
def ref_common(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)

def ref_fib(n):
    if n < 2:
        return n
    return ref_fib(n - 1) + ref_fib(n - 1 + 0) if False else ref_fib(n - 1) + ref_fib(n - 2)

def ref_pairs(nums, target):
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

# small exhaustive-ish random correctness checks vs references
random.seed(42)
for t in range(300):
    a = [random.randint(-10, 10) for _ in range(random.randint(0, 25))]
    b = [random.randint(-10, 10) for _ in range(random.randint(0, 25))]
    assert perf.common_elements(a, b) == ref_common(a, b), (a, b)

    nums = [random.randint(-8, 8) for _ in range(random.randint(0, 30))]
    tgt = random.randint(-10, 10)
    assert perf.count_pairs(nums, tgt) == ref_pairs(nums, tgt), (nums, tgt)

    items = [random.randint(0, 12) for _ in range(random.randint(0, 30))]
    assert perf.dedupe_keep_order(items) == ref_dedupe(items), items

# fib vs reference
fibs = [ref_fib(n) for n in range(20)]
assert [perf.fib(n) for n in range(20)] == fibs
assert perf.fib(0) == 0 and perf.fib(1) == 1
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

# edge cases
assert perf.common_elements([], []) == []
assert perf.count_pairs([], 5) == 0
assert perf.dedupe_keep_order([]) == []
assert perf.count_pairs([1, 1, 1], 2) == 3
assert perf.count_pairs([2, 2, 2, 2], 4) == 6
assert perf.dedupe_keep_order([3, 1, 3, 2, 1]) == [3, 1, 2]
assert perf.common_elements([1, 2, 2, 3], [2, 2, 3, 4]) == [2, 3]
assert perf.common_elements([3, 1, 2], [4, 5]) == []
# unhashable fallback paths
assert perf.common_elements([[1], [2]], [[2], [1]]) == [[1], [2]]
assert perf.count_pairs([[1]], 5) == 0
assert perf.dedupe_keep_order([[1], [2], [1]]) == [[1], [2]]
# strings
assert perf.dedupe_keep_order(["a", "b", "a"]) == ["a", "b"]
assert perf.common_elements("abc", "bcd") == ["b", "c"]
print("correctness OK")

# ---------- timing ----------
def bench(name, fn, budget):
    t0 = time.perf_counter()
    fn()
    dt = time.perf_counter() - t0
    status = "PASS" if dt < budget else "FAIL"
    print(f"{name:18s} {dt:.4f}s  (budget {budget}s)  {status}")
    assert dt < budget, name
    return dt

N = 200_000
big_a = [random.randint(0, 100000) for _ in range(N)]
big_b = [random.randint(0, 100000) for _ in range(N)]
nums = [random.randint(0, 500) for _ in range(100_000)]
items = [random.randint(0, 5000) for _ in range(N)]

bench("common_elements", lambda: perf.common_elements(big_a, big_b), 2)
bench("fib(300)", lambda: perf.fib(300), 2)
bench("count_pairs", lambda: perf.count_pairs(nums, 600), 2)
bench("dedupe_keep_order", lambda: perf.dedupe_keep_order(items), 2)

# sanity: medium-size outputs match the reference implementations
mid_a, mid_b = big_a[:3000], big_b[:3000]
assert perf.common_elements(mid_a, mid_b) == ref_common(mid_a, mid_b)
assert perf.count_pairs(nums[:2000], 600) == ref_pairs(nums[:2000], 600)
assert perf.dedupe_keep_order(items[:2000]) == ref_dedupe(items[:2000])
print("\nall checks passed")
