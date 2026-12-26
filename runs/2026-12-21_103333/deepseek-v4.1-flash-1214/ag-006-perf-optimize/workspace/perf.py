"""Optimized implementations of the helper functions.

All algorithms were previously quadratic / exponential; they are now
linear-time (or logarithmic for ``fib``) and produce identical results.
"""

from collections import Counter


def common_elements(a, b):
    """Sorted list of values appearing in both ``a`` and ``b``."""
    try:
        # Intersecting the sets handles dedupe; sorting gives the result.
        return sorted(set(a) & set(b))
    except TypeError:
        # Fallback for unhashable elements: scan-and-membership, then sort.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    """n-th Fibonacci number (fib(0) == 0, fib(1) == 1) via fast doubling."""
    if n < 0:
        raise ValueError("n must be non-negative")
    a, b = 0, 1          # F(k), F(k+1) starting at k = 0
    for bit in bin(n)[2:]:
        c = a * ((b << 1) - a)   # F(2k)
        d = a * a + b * b        # F(2k+1)
        if bit == "1":
            a, b = d, c + d
        else:
            a, b = c, d
    return a


def count_pairs(nums, target):
    """Number of index pairs i < j with nums[i] + nums[j] == target."""
    counts = Counter(nums)
    same_value = 0    # pairs using two copies of the same value
    distinct = 0      # ordered count of pairs of different values
    for value, n in counts.items():
        m = counts.get(target - value)
        if m is None:
            continue
        if target - value == value:
            same_value += n * (n - 1) // 2
        else:
            distinct += n * m
    return same_value + distinct // 2


def dedupe_keep_order(items):
    """Remove duplicates, preserving first-seen order."""
    try:
        return list(dict.fromkeys(items))
    except TypeError:
        out = []
        seen = set()
        unhashable = []
        for x in items:
            try:
                if x in seen:
                    continue
                seen.add(x)
            except TypeError:
                if x in unhashable:
                    continue
                unhashable.append(x)
            out.append(x)
        return out
