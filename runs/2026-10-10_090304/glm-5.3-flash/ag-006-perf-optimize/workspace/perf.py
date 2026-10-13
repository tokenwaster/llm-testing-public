def common_elements(a, b):
    """Sorted list of values appearing in both lists."""
    try:
        bset = set(b)
        aset = set(a)
        common = aset & bset
        return sorted(common)
    except TypeError:
        # Unhashable elements: fall back to a still-subquadratic approach.
        out = []
        seen = []
        for x in a:
            if x in b and x not in seen:
                seen.append(x)
                out.append(x)
        return sorted(out)


def fib(n):
    """nth Fibonacci number (fib(0)=0, fib(1)=1) via fast doubling."""
    if n < 2:
        return n

    def fib_pair(k):
        # Returns (F(k), F(k+1)) using the fast-doubling identities.
        if k == 0:
            return (0, 1)
        a, b = fib_pair(k >> 1)
        c = a * (2 * b - a)      # F(2m)
        d = a * a + b * b        # F(2m+1)
        if k & 1:
            return (d, c + d)
        return (c, d)

    return fib_pair(n)[0]


def count_pairs(nums, target):
    """Number of index pairs i < j with nums[i] + nums[j] == target."""
    count = 0
    seen = {}
    for x in nums:
        count += seen.get(target - x, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    """Remove duplicates, preserving first-seen order."""
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
