"""Performance-optimized versions of the original helper functions.

The public API (function names, signatures, and exact return values) is
unchanged; only the algorithms have been improved:

- ``common_elements``   : O(n + m) set intersection instead of O(n*m) scans
- ``fib``               : O(n) iterative instead of O(2**n) recursion
- ``count_pairs``       : O(n) hash-counter instead of O(n**2) double loop
- ``dedupe_keep_order`` : O(n) hash-set instead of O(n**2) list scans

Each fast path falls back to the original (slow but fully general) logic if
the input contains unhashable items, so results stay identical in every case.
"""

from collections import Counter


def common_elements(a, b):
    """Sorted list of values appearing in both lists."""
    # Materialize once so generators / one-shot iterables stay correct even
    # if we have to fall back to the general path below.
    a = list(a)
    b = list(b)
    try:
        return sorted(set(a) & set(b))
    except TypeError:
        # Unhashable items: use the original membership-based semantics.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    """nth Fibonacci number (fib(0)=0, fib(1)=1)."""
    if n < 2:
        return n
    prev, cur = 0, 1
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
    return cur


def count_pairs(nums, target):
    """Number of index pairs i<j with nums[i]+nums[j] == target."""
    try:
        counts = Counter(nums)
    except TypeError:
        counts = None

    if counts is not None:
        try:
            count = 0
            seen = set()
            for value, cnt in counts.items():
                other = target - value
                if other in counts:
                    if other == value:
                        # Pairs formed by two indices holding the same value.
                        count += cnt * (cnt - 1) // 2
                    elif other not in seen:
                        # Count each unordered value pair exactly once.
                        count += cnt * counts[other]
                seen.add(value)
            return count
        except TypeError:
            pass

    # General fallback: original O(n**2) scan (unhashable / exotic items).
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count


def dedupe_keep_order(items):
    """Remove duplicates, preserving first-seen order."""
    items = list(items)
    seen = set()
    out = []
    try:
        for x in items:
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out
    except TypeError:
        # Unhashable items: original membership-based semantics.
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
