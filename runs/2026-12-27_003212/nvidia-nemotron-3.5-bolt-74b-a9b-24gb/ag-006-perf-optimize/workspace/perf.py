def common_elements(a, b):
    b_set = set(b)
    out_set = {x for x in a if x in b_set}
    return sorted(out_set)


def fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    counts = {}
    count = 0
    for num in nums:
        count += counts.get(target - num, 0)
        counts[num] = counts.get(num, 0) + 1
    return count


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out