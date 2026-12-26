from collections import Counter


def common_elements(a, b):
    try:
        sb = set(b)
        # iterate a so the kept representative matches first-seen order in a
        return sorted(dict.fromkeys(x for x in a if x in sb))
    except TypeError:
        # unhashable values: fall back to equality-based scan
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    if type(target) is int and all(type(x) is int for x in nums):
        seen = Counter()
        count = 0
        for x in nums:
            count += seen[target - x]
            seen[x] += 1
        return count
    # non-integer inputs: keep exact pairwise semantics (float rounding etc.)
    count = 0
    n = len(nums)
    for i in range(n):
        ni = nums[i]
        for j in range(i + 1, n):
            if ni + nums[j] == target:
                count += 1
    return count


def dedupe_keep_order(items):
    try:
        return list(dict.fromkeys(items))
    except TypeError:
        # unhashable items: fall back to equality-based scan
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
