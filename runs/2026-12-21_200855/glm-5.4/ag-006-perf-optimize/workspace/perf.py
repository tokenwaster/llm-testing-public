"""Optimized implementations (same results, much faster)."""


def _all_hashable(seq):
    for x in seq:
        try:
            hash(x)
        except TypeError:
            return False
    return True


def _common_elements_slow(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def common_elements(a, b):
    if not _all_hashable(a) or not _all_hashable(b):
        return _common_elements_slow(a, b)
    return sorted(set(a).intersection(b))


def fib(n):
    if n < 2:
        return n
    # Fast doubling: returns (F(k), F(k+1))
    def _fib_pair(k):
        if k == 0:
            return (0, 1)
        f_k, f_k1 = _fib_pair(k >> 1)
        c = f_k * ((f_k1 << 1) - f_k)
        d = f_k * f_k + f_k1 * f_k1
        if k & 1:
            return (d, c + d)
        return (c, d)

    return _fib_pair(n)[0]


def _count_pairs_slow(nums, target):
    count = 0
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            if nums[i] + nums[j] == target:
                count += 1
    return count


def count_pairs(nums, target):
    if not _all_hashable(nums):
        return _count_pairs_slow(nums, target)

    counts = {}
    for x in nums:
        counts[x] = counts.get(x, 0) + 1

    total = 0
    for value, cnt in counts.items():
        complement = target - value
        if complement == value:
            total += cnt * (cnt - 1)
        elif complement in counts:
            total += cnt * counts[complement]
    return total // 2


def _dedupe_slow(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


def dedupe_keep_order(items):
    if not _all_hashable(items):
        return _dedupe_slow(items)
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
