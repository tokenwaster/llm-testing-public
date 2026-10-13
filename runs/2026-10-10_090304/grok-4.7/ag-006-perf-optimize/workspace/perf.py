from collections import Counter


def common_elements(a, b):
    return sorted(set(a) & set(b))


def fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    freq = Counter(nums)
    count = 0
    for x, c in freq.items():
        y = target - x
        if x < y:
            count += c * freq[y]
        elif x == y:
            count += c * (c - 1) // 2
    return count


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
