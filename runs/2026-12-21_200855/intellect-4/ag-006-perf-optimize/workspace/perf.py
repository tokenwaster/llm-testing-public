"""Optimized versions of perf module functions (identical results, fast)."""

from collections import Counter


def common_elements(a, b):
    """Sorted list of values appearing in both lists."""
    try:
        return sorted(set(a) & set(b))
    except TypeError:
        # Fallback for unhashable elements: keep original semantics.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    """nth Fibonacci number (fib(0)=0, fib(1)=1)."""
    if n < 2:
        return n
    prev, curr = 0, 1
    for _ in range(2, n + 1):
        prev, curr = curr, prev + curr
    return curr


def count_pairs(nums, target):
    """Number of index pairs i<j with nums[i]+nums[j] == target."""
    try:
        freq = {}
        count = 0
        for x in nums:
            count += freq.get(target - x, 0)
            freq[x] = freq.get(x, 0) + 1
        return count
    except TypeError:
        # Fallback for unhashable elements: original O(n^2) scan.
        count = 0
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    count += 1
        return count


def dedupe_keep_order(items):
    """Remove duplicates, preserving first-seen order."""
    try:
        return list(dict.fromkeys(items))
    except TypeError:
        # Fallback for unhashable elements.
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
