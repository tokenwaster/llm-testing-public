def common_elements(a, b):
    return sorted(set(a) & set(b))


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def count_pairs(nums, target):
    freq = {}
    count = 0
    for num in nums:
        comp = target - num
        count += freq.get(comp, 0)
        freq[num] = freq.get(num, 0) + 1
    return count


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
