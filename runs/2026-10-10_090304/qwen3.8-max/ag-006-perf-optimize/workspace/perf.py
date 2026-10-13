"""Fast implementations of the four helpers.

Results are identical to the original (naive) versions; only the algorithms
changed:

* ``common_elements``   O(n*m)  ->  O(n + m)   via set intersection
* ``fib``               O(2^n)  ->  O(log n)   via fast doubling
* ``count_pairs``       O(n^2)  ->  O(n)       via a running "seen" map
* ``dedupe_keep_order`` O(n^2)  ->  O(n)       via dict key insertion order

Standard library only.  Each function keeps a naive fallback for pathological
inputs (e.g. unhashable elements) so the observable behaviour is unchanged.
"""

__all__ = ["common_elements", "fib", "count_pairs", "dedupe_keep_order"]


def _as_sequence(data):
    """Return ``data`` as a re-iterable sequence (lists/tuples pass through)."""
    if isinstance(data, (list, tuple)):
        return data
    return list(data)


def common_elements(a, b):
    """Sorted list of the distinct values that appear in both ``a`` and ``b``."""
    a = _as_sequence(a)
    b = _as_sequence(b)
    try:
        left = set(a)
        right = set(b)
    except TypeError:
        # Unhashable elements (lists, dicts, ...): keep the original semantics.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)
    # Iterate the smaller set, probe the larger one.
    if len(left) > len(right):
        left, right = right, left
    return sorted(left.intersection(right))


def fib(n):
    """n-th Fibonacci number (fib(0) == 0, fib(1) == 1) using fast doubling."""
    if n < 2:
        # Matches the original base case exactly (including negative inputs).
        return n
    a, b = 0, 1  # F(0), F(1)
    for bit in bin(n)[2:]:
        # F(2k)   = F(k) * (2*F(k+1) - F(k))
        # F(2k+1) = F(k)^2 + F(k+1)^2
        c = a * ((b << 1) - a)
        d = a * a + b * b
        if bit == "1":
            a, b = d, c + d
        else:
            a, b = c, d
    return a


def count_pairs(nums, target):
    """Number of index pairs i < j with nums[i] + nums[j] == target."""
    nums = _as_sequence(nums)
    seen = {}
    total = 0
    try:
        for x in nums:
            # Every earlier element equal to (target - x) forms a valid pair.
            total += seen.get(target - x, 0)
            seen[x] = seen.get(x, 0) + 1
    except TypeError:
        # Elements that do not support subtraction (e.g. strings): naive path.
        total = 0
        n = len(nums)
        for i in range(n):
            xi = nums[i]
            for j in range(i + 1, n):
                if xi + nums[j] == target:
                    total += 1
        return total
    return total


def dedupe_keep_order(items):
    """Remove duplicates while preserving first-seen order."""
    items = _as_sequence(items)
    try:
        # dict preserves insertion order and keeps the first-seen key object.
        return list(dict.fromkeys(items))
    except TypeError:
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
