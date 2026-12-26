def common_elements(a, b):
    # Values present in both lists; duplicates in either list are irrelevant
    # because the result is a sorted list of distinct values.
    return sorted(set(a) & set(b))


def fib(n):
    if n < 2:
        return n
    # Iterative fast doubling: O(log n)
    def _fib_pair(k):
        # returns (F(k), F(k+1))
        if k == 0:
            return (0, 1)
        a, b = _fib_pair(k >> 1)
        c = a * ((b << 1) - a)  # F(2k)
        d = a * a + b * b        # F(2k+1)
        if k & 1:
            return (d, c + d)
        return (c, d)

    return _fib_pair(n)[0]


def count_pairs(nums, target):
    from collections import Counter

    counts = Counter(nums)
    total = 0
    for v, c in counts.items():
        c2 = target - v
        if c2 not in counts:
            continue
        if c2 == v:
            # pairs of two indices both holding v
            total += c * (c - 1) // 2
        elif v < c2:
            # count each unordered pair of indices once
            total += c * counts[c2]
    return total


def dedupe_keep_order(items):
    # dict preserves insertion order and drops duplicates.
    return list(dict.fromkeys(items))
