from bisect import bisect_left, bisect_right
from math import isfinite


def common_elements(a, b):
    try:
        members = set(b)
        out = dict.fromkeys(x for x in a if x in members)
    except TypeError:
        # Lists can also contain comparable, unhashable values.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
    return sorted(out)


def fib(n):
    if n < 2:
        return n

    try:
        steps = range(1, n)
    except TypeError:
        return fib(n - 1) + fib(n - 2)

    previous, current = 0, 1
    for _ in steps:
        previous, current = current, previous + current
    return current


def count_pairs(nums, target):
    if type(target) in (int, bool) and all(type(x) in (int, bool) for x in nums):
        counts = {}
        total = 0
        for x in nums:
            total += counts.get(target - x, 0)
            counts[x] = counts.get(x, 0) + 1
        return total

    # Search actual sums so floating-point rounding matches the original.
    # The integer bound keeps mixed int and float sums monotonic in sorted order.
    exact_integer_limit = 2**52
    if type(target) in (int, bool, float) and all(
        (type(x) is float and isfinite(x))
        or (type(x) in (int, bool) and abs(x) <= exact_integer_limit)
        for x in nums
    ):
        if target != target:  # NaN never compares equal to a sum.
            return 0
        ordered = sorted(nums)
        total = 0
        for i, x in enumerate(ordered):
            def pair_sum(y):
                return x + y

            first = bisect_left(ordered, target, lo=i + 1, key=pair_sum)
            end = bisect_right(ordered, target, lo=first, key=pair_sum)
            total += end - first
        return total

    total = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                total += 1
    return total


def dedupe_keep_order(items):
    out = []
    seen = set()
    iterator = iter(items)
    for x in iterator:
        try:
            if x in seen:
                continue
            seen.add(x)
        except TypeError:
            # Later hashable values can compare equal to an unhashable value.
            if x not in out:
                out.append(x)
            break
        out.append(x)

    for x in iterator:
        if x not in out:
            out.append(x)
    return out
