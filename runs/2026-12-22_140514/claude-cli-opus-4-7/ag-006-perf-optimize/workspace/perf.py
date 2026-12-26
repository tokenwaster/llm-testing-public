from collections import Counter


def common_elements(a, b):
    return sorted(set(a) & set(b))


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
    for v, c in counts.items():
        complement = target - v
        if complement == v:
            total += c * (c - 1)
        elif complement in counts:
            total += c * counts[complement]
    return total // 2


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
