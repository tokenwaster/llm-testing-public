"""Differential + timing checks for perf.py against the naive reference."""

import random
import sys
import time

import perf


# ---------------------------------------------------------------- references
def ref_common_elements(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def ref_fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def ref_count_pairs(nums, target):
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


def check(label, got, want):
    ok = got == want and type(got) is type(want)
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        print("   got :", repr(got))
        print("   want:", repr(want))
    return ok


def main():
    random.seed(1234)
    all_ok = True

    # ---- common_elements -------------------------------------------------
    cases = [
        ([], []),
        ([1], []),
        ([], [1]),
        ([1, 2, 3], [3, 2, 1]),
        ([1, 1, 1, 2], [2, 2, 3]),
        ([-5, 0, 5, 5, 7], [7, 5, -5]),
        ([1.5, 2.5, 3], [3, 1.5]),
        (["a", "b", "c", "a"], ["c", "d", "b"]),
        ([True, 1, 2], [1, 2, 3]),
        ([[1, 2], [3]], [[3], [1, 2]]),          # unhashable fallback
        ([3, 1, 2, 1], [1, 3, 3]),
    ]
    for a, b in cases:
        all_ok &= check("common_elements(%r, %r)" % (a, b),
                        perf.common_elements(a, b), ref_common_elements(a, b))
    for _ in range(200):
        a = [random.randint(-20, 20) for _ in range(random.randint(0, 40))]
        b = [random.randint(-20, 20) for _ in range(random.randint(0, 40))]
        all_ok &= perf.common_elements(a, b) == ref_common_elements(a, b)
    print("PASS common_elements random fuzz" if all_ok else "FAIL fuzz")

    # ---- fib -------------------------------------------------------------
    for n in list(range(0, 80)) + [100, 200, 300, 500, 1000]:
        all_ok &= check("fib(%d)" % n, perf.fib(n), ref_fib(n)) if n <= 5 else (
            perf.fib(n) == ref_fib(n))
    for n in (-1, -10):
        all_ok &= perf.fib(n) == ref_fib(n)
    print("known values:", perf.fib(0), perf.fib(1), perf.fib(10), perf.fib(300) == ref_fib(300))

    # ---- count_pairs -----------------------------------------------------
    pcases = [
        ([], 0),
        ([1], 2),
        ([1, 1], 2),
        ([1, 1, 1], 2),
        ([1, 2, 3, 4, 5], 6),
        ([0, 0, 0, 0], 0),
        ([-1, 1, 2, -2, 3], 0),
        ([5, 5, 5, 5, 5], 10),
        ([1.5, 2.5, 0.5], 4.0),
        ([2, 3, 4, 2, 3], 5),
    ]
    for nums, target in pcases:
        all_ok &= check("count_pairs(%r, %r)" % (nums, target),
                        perf.count_pairs(nums, target),
                        ref_count_pairs(nums, target))
    for _ in range(200):
        nums = [random.randint(-10, 10) for _ in range(random.randint(0, 40))]
        target = random.randint(-10, 10)
        all_ok &= perf.count_pairs(nums, target) == ref_count_pairs(nums, target)
    print("PASS count_pairs random fuzz" if all_ok else "FAIL count_pairs fuzz")

    # ---- dedupe_keep_order ----------------------------------------------
    dcases = [
        [],
        [1, 2, 3],
        [1, 1, 1],
        [3, 1, 3, 2, 1],
        ["a", "b", "a", "c"],
        [1, True, 2, 1.0],
        [[1], [1], [2]],           # unhashable fallback
        [None, None, 0, False],
    ]
    for items in dcases:
        all_ok &= check("dedupe_keep_order(%r)" % (items,),
                        perf.dedupe_keep_order(items), ref_dedupe(items))
    for _ in range(200):
        items = [random.randint(-15, 15) for _ in range(random.randint(0, 40))]
        all_ok &= perf.dedupe_keep_order(items) == ref_dedupe(items)
    print("PASS dedupe random fuzz" if all_ok else "FAIL dedupe fuzz")

    # ---- generators / iterators still work -------------------------------
    all_ok &= perf.common_elements(iter([1, 2, 3]), iter([2, 3, 4])) == [2, 3]
    all_ok &= perf.dedupe_keep_order(iter([1, 1, 2])) == [1, 2]
    all_ok &= perf.count_pairs(iter([1, 2, 3]), 4) == 1

    # ---- timing ----------------------------------------------------------
    print("\n--- timings ---")
    a = [random.randint(0, 1_000_000) for _ in range(200_000)]
    b = [random.randint(0, 1_000_000) for _ in range(200_000)]
    t = time.perf_counter(); r1 = perf.common_elements(a, b); d1 = time.perf_counter() - t
    print("common_elements 200k x 200k: %.4fs (result len %d)" % (d1, len(r1)))

    t = time.perf_counter(); r2 = perf.fib(300); d2 = time.perf_counter() - t
    print("fib(300): %.6fs -> %d" % (d2, r2))
    assert r2 == ref_fib(300)

    nums = [random.randint(-500_000, 500_000) for _ in range(100_000)]
    t = time.perf_counter(); r3 = perf.count_pairs(nums, 12345); d3 = time.perf_counter() - t
    print("count_pairs 100k: %.4fs -> %d" % (d3, r3))

    items = [random.randint(0, 50_000) for _ in range(200_000)]
    t = time.perf_counter(); r4 = perf.dedupe_keep_order(items); d4 = time.perf_counter() - t
    print("dedupe_keep_order 200k: %.4fs (result len %d)" % (d4, len(r4)))

    # worst case for dedupe: all unique
    uniq = list(range(200_000))
    t = time.perf_counter(); perf.dedupe_keep_order(uniq); d5 = time.perf_counter() - t
    print("dedupe_keep_order 200k all-unique: %.4fs" % d5)

    timings_ok = max(d1, d2, d3, d4, d5) < 2.0
    print("\ntimings under 2s:", timings_ok)
    print("ALL CORRECTNESS CHECKS PASSED:", bool(all_ok))
    return 0 if (all_ok and timings_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
