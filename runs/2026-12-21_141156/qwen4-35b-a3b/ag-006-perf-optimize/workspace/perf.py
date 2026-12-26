from collections import Counter


def common_elements(a, b):
    # Sorted list of unique values appearing in both lists.
    return sorted(set(a) & set(b))


_fib_cache = [0, 1]


def fib(n):
    if n < 2:
        return n
    cache = _fib_cache
    if n >= len(cache):
        a, b = cache[-2], cache[-1]
        for _ in range(n + 1 - len(cache)):
            a, b = b, a + b
            cache.append(b)
    return cache[n]


def count_pairs(nums, target):
    # Count index pairs i < j with nums[i] + nums[j] == target in O(n).
    seen = Counter()
    count = 0
    for x in nums:
        complement = target - x
        c = seen.get(complement)
        if c:
            count += c
        seen[x] += 1
    return count


def dedupe_keep_order(items):
    seen = set()
    add = seen.add
    out = []
    out_append = out.append
    for x in items:
        if x not in seen:
            add(x)
            out_append(x)
    return out