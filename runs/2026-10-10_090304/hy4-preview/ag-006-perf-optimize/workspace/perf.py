"""Collection of small helpers, optimized.

Every function here returns exactly the same value as the straightforward
reference implementation it replaces; only the complexity changed:

    common_elements     O(n*m)   -> O(n + m)           (hash-based intersection)
    fib                 O(phi^n) -> O(log n)           (fast doubling)
    count_pairs         O(n^2)   -> O(n)               (running frequency table)
    dedupe_keep_order   O(n^2)   -> O(n)               (hash-based "seen" set)

The hash-based paths require hashable values.  If a caller passes unhashable
items (e.g. lists or dicts) the original equality-based scan is used instead,
so the observable behaviour never changes.
"""

from collections import Counter


def common_elements(a, b):
    """Return the sorted list of distinct values present in both ``a`` and ``b``."""
    a = list(a)
    b = list(b)
    try:
        return sorted(set(a) & set(b))
    except TypeError:
        return _common_elements_slow(a, b)


def _common_elements_slow(a, b):
    """Original O(n*m) scan, used only when the values are not hashable."""
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def fib(n):
    """Return the nth Fibonacci number (fib(0) == 0, fib(1) == 1)."""
    if n < 2:
        return n
    # Fast doubling: walk the bits of n from the most significant one downwards,
    # maintaining (F(k), F(k+1)) for the prefix k read so far.
    a, b = 0, 1
    for bit in bin(n)[2:]:
        # (F(2k), F(2k+1)) from (F(k), F(k+1))
        c = a * (2 * b - a)
        d = a * a + b * b
        if bit == "1":
            a, b = d, c + d  # k <- 2k + 1
        else:
            a, b = c, d  # k <- 2k
    return a


def count_pairs(nums, target):
    """Return the number of index pairs i < j with nums[i] + nums[j] == target."""
    items = list(nums)
    try:
        counts = Counter()
        total = 0
        for x in items:
            # Every earlier index holding (target - x) forms one valid pair.
            total += counts[target - x]
            counts[x] += 1
        return total
    except TypeError:
        return _count_pairs_slow(items, target)


def _count_pairs_slow(items, target):
    """Original O(n^2) scan, used only when the values are not hashable."""
    count = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] + items[j] == target:
                count += 1
    return count


def dedupe_keep_order(items):
    """Return ``items`` with duplicates removed, keeping first-seen order."""
    out = []
    seen = set()
    it = iter(items)
    for x in it:
        try:
            if x in seen:
                continue
            seen.add(x)
        except TypeError:
            # Unhashable item: finish with the original equality-based scan.
            rest = [x]
            rest.extend(it)
            for y in rest:
                if y not in out:
                    out.append(y)
            return out
        out.append(x)
    return out
