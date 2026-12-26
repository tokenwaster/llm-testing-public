def common_elements(a, b):
    set_b = set(b)
    seen = set()
    out = []
    for x in a:
        if x in set_b and x not in seen:
            out.append(x)
            seen.add(x)
    return sorted(out)


def fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    from collections import Counter
    freq = Counter(nums)
    total = 0
    for x, cnt in freq.items():
        y = target - x
        if y in freq:
            if y == x:
                total += cnt * (cnt - 1) // 2
            elif y < x:
                total += cnt * freq[y]
    return total


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            out.append(x)
            seen.add(x)
    return out
