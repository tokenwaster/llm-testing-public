def common_elements(a, b):
    from collections import Counter
    cnt = Counter(a)
    seen = set()
    out = []
    for x in b:
        if cnt[x] > 0 and x not in seen:
            seen.add(x)
            out.append(x)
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
    cnt = Counter(nums)
    seen = set()
    count = 0
    for x in nums:
        complement = target - x
        if complement in cnt and complement not in seen:
            if complement == x:
                count += cnt[x] * (cnt[x] - 1) // 2
            else:
                count += cnt[x] * cnt[complement]
            seen.add(x)
    return count


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
