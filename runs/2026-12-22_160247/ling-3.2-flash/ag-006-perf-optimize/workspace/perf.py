"""Performance-optimized utility functions.

Behavior is identical to the original (naive) implementations, but each
function now uses an algorithm that scales to large inputs.
"""


def common_elements(a, b):
    """Sorted list of values appearing in both lists (no duplicates)."""
    try:
        return sorted(set(a) & set(b))
    except TypeError:  # unhashable elements: fall back to the naive method
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    """nth Fibonacci number (fib(0)=0, fib(1)=1) via fast doubling."""
    if n < 0:
        # Preserve the original recursion's behavior for negative input:
        # fib(-1) calls fib(-2) + fib(0) -> infinite recursion.
        raise RecursionError("maximum recursion depth exceeded")
    a, b = 0, 1  # F(0), F(1)
    for bit in bin(n)[2:]:
        # Doubling identities:
        #   F(2k)   = F(k) * (2*F(k+1) - F(k))
        #   F(2k+1) = F(k)^2 + F(k+1)^2
        c = a * ((b << 1) - a)
        d = a * a + b * b
        if bit == "0":
            a, b = c, d
        else:
            a, b = d, c + d
    return a


def count_pairs(nums, target):
    """Number of index pairs i<j with nums[i] + nums[j] == target."""
    try:
        count = 0
        seen = {}
        get = seen.get
        for x in nums:
            count += get(target - x, 0)
            seen[x] = get(x, 0) + 1
        return count
    except TypeError:  # unhashable elements: fall back to the naive method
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
    except TypeError:  # unhashable elements: fall back to the naive method
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
