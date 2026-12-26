"""Fast implementations. Behaviour matches the original naive versions."""

from collections import Counter


class _Membership:
    """`x in container` with list semantics (==), but O(1) for hashable values.

    Hashable members live in a set; unhashable ones (lists, dicts, sets...)
    are kept in a side list and scanned linearly, so results match what a
    plain list scan would give even for mixed / unhashable data.
    """

    __slots__ = ("_all", "_hashed", "_unhashable")

    def __init__(self, items=()):
        self._all = []
        self._hashed = set()
        self._unhashable = []
        for x in items:
            self.add(x)

    def add(self, x):
        self._all.append(x)
        try:
            self._hashed.add(x)
        except TypeError:
            self._unhashable.append(x)

    def __contains__(self, x):
        try:
            if x in self._hashed:
                return True
        except TypeError:
            # x itself is unhashable: fall back to a full linear scan.
            return x in self._all
        # Hashable x may still equal an unhashable member (e.g. frozenset == set).
        return bool(self._unhashable) and x in self._unhashable


def common_elements(a, b):
    in_b = _Membership(b)
    seen = _Membership()
    out = []
    for x in a:
        if x in in_b and x not in seen:
            seen.add(x)
            out.append(x)
    return sorted(out)


def _fib_generic(n, memo):
    # Same recurrence as the original, memoised; used only for non-int input.
    if n < 2:
        return n
    if n in memo:
        return memo[n]
    result = _fib_generic(n - 1, memo) + _fib_generic(n - 2, memo)
    memo[n] = result
    return result


def fib(n):
    if n < 2:
        return n
    if not isinstance(n, int):
        return _fib_generic(n, {})
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def _count_pairs_naive(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count


def count_pairs(nums, target):
    # The hash-based method relies on `a + b == target  <=>  b == target - a`,
    # which is exact for ints but not for floats (rounding) or arbitrary
    # objects. Anything that is not pure-int uses the original exact scan.
    if type(target) not in (int, bool) or any(type(x) not in (int, bool) for x in nums):
        return _count_pairs_naive(nums, target)
    seen = Counter()
    count = 0
    for x in nums:
        count += seen[target - x]
        seen[x] += 1
    return count


def dedupe_keep_order(items):
    seen = _Membership()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
