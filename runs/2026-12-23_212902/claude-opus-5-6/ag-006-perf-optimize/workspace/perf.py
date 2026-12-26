def common_elements(a, b):
    try:
        in_b = set(b)
        out = [x for x in dict.fromkeys(a) if x in in_b]
    except TypeError:  # unhashable elements: fall back to equality scans
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
    return sorted(out)


def fib(n):
    if n < 2:
        return n
    prev, cur = 0, 1
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
    return cur


def count_pairs(nums, target):
    if isinstance(target, float) and target.is_integer():
        target = int(target)
    if isinstance(target, int) and all(isinstance(x, int) for x in nums):
        count = 0
        seen = {}
        for x in nums:
            count += seen.get(target - x, 0)
            seen[x] = seen.get(x, 0) + 1
        return count
    # Non-integers: `target - x` may round differently from `x + y`,
    # so compare the actual sums to stay exact.
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count


def dedupe_keep_order(items):
    try:
        return list(dict.fromkeys(items))
    except TypeError:  # unhashable elements: fall back to equality scans
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
