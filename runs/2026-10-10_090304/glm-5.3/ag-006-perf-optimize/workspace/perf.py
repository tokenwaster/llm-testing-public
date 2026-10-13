"""Optimized versions of the perf helpers.

Same names, same signatures, same exact results -- just fast algorithms:

* common_elements   : O(n + m) via hash sets instead of repeated list scans
* fib               : O(n) iteration instead of exponential recursion
* count_pairs       : O(n) single pass with a "seen" counter instead of O(n^2)
* dedupe_keep_order : O(n) with a seen-set instead of O(n^2) list membership

For inputs containing unhashable values (where the fast path is impossible),
each function falls back to the original straightforward logic so that the
observable behavior stays identical.
"""

from collections import Counter


def common_elements(a, b):
    """Sorted list of the values present in both ``a`` and ``b``."""
    try:
        b_set = set(b)
        return sorted(x for x in set(a) if x in b_set)
    except TypeError:  # unhashable elements -- do it the slow but safe way
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    """Return the n-th Fibonacci number (fib(0) == 0, fib(1) == 1)."""
    if n < 2:
        return n
    prev, cur = 0, 1
    for _ in range(2, n + 1):
        prev, cur = cur, prev + cur
    return cur


def count_pairs(nums, target):
    """Count index pairs i < j with nums[i] + nums[j] == target."""
    seen = Counter()
    count = 0
    try:
        for num in nums:
            count += seen[target - num]
            seen[num] += 1
    except TypeError:  # unhashable elements -- fall back to brute force
        count = 0
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    count += 1
    return count


def dedupe_keep_order(items):
    """Remove duplicates from ``items``, keeping first-seen order."""
    out = []
    seen = set()
    add = seen.add
    try:
        for x in items:
            if x not in seen:
                out.append(x)
                add(x)
    except TypeError:  # unhashable items -- fall back to list membership
        out = []
        for x in items:
            if x not in out:
                out.append(x)
    return out
