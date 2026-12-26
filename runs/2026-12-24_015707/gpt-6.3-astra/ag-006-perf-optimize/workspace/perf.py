def common_elements(a, b):
    try:
        lookup = set(b)
    except TypeError:  # Unhashable values require equality-based membership.
        lookup = b
    common = []
    for x in dedupe_keep_order(a):
        try:
            present = x in lookup
        except TypeError:
            present = x in b
        if present:
            common.append(x)
    return sorted(common)


def fib(n):
    if n < 2:
        return n
    prev, curr = 0, 1
    for _ in range(1, n):
        prev, curr = curr, prev + curr
    return curr


def count_pairs(nums, target):
    seen = {}
    count = 0
    for x in nums:
        # Only earlier indices can pair with this occurrence.
        count += seen.get(target - x, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    seen = set()
    out = []
    unhashable = []
    for x in items:
        try:
            if x in seen or x in unhashable:
                continue
            seen.add(x)
        except TypeError:
            if x in out:
                continue
            unhashable.append(x)
        out.append(x)
    return out
