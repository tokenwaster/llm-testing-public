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
    counts = Counter(nums)
    total = 0
    for x, c in counts.items():
        need = target - x
        if need == x:
            total += c * (c - 1)
        elif need in counts:
            total += c * counts[need]
    return total // 2


def dedupe_keep_order(items):
    return list(dict.fromkeys(items))
