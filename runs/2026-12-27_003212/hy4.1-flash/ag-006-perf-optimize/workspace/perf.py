"""Optimized versions of the utility functions."""

from functools import lru_cache


def common_elements(a, b):
    try:
        return sorted(set(a) & set(b))
    except TypeError:
        # Fallback for unhashable elements: preserve original equality semantics.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    if n < 2:
        return n
    if not isinstance(n, int):
        # Preserve exact behavior for non-integer numeric inputs.
        @lru_cache(maxsize=None)
        def _fib(k):
            if k < 2:
                return k
            return _fib(k - 1) + _fib(k - 2)

        return _fib(n)
    # Iterative fast doubling: O(log n) big-integer operations.
    # (a, b) == (F(k), F(k + 1)) for the prefix of bits processed so far.
    a, b = 0, 1
    for bit in bin(n)[2:]:
        c = a * (2 * b - a)          # F(2k)
        d = a * a + b * b            # F(2k + 1)
        if bit == "1":
            a, b = d, c + d          # F(2k + 1), F(2k + 2)
        else:
            a, b = c, d
    return a


def count_pairs(nums, target):
    try:
        seen = {}
        count = 0
        for x in nums:
            count += seen.get(target - x, 0)
            seen[x] = seen.get(x, 0) + 1
        return count
    except TypeError:
        # Fallback for unhashable elements.
        count = 0
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    count += 1
        return count


def dedupe_keep_order(items):
    try:
        return list(dict.fromkeys(items))
    except TypeError:
        # Fallback for unhashable elements.
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
