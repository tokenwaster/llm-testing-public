def common_elements(a, b):
    s = set(b)
    seen = set()
    out = []
    for x in a:
        if x in s and x not in seen:
            out.append(x)
            seen.add(x)
    return sorted(out)


def fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    from collections import Counter
    cnt = Counter(nums)
    total = 0
    for x, c in cnt.items():
        y = target - x
        if y in cnt:
            if x < y:
                total += c * cnt[y]
            elif x == y:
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
