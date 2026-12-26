from collections import Counter


def common_elements(a, b):
    b_set = set(b)
    out = [x for x in a if x in b_set]
    return sorted(out)


def fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    counts = Counter(nums)
    total = 0
    for x, c in counts.items():
        y = target - x
        if y > x:
            total += c * counts.get(y, 0)
        elif y == x:
            total += c * (c - 1) // 2
    return total


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
