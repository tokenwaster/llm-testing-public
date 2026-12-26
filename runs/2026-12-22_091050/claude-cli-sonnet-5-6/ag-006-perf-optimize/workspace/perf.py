from collections import Counter


def common_elements(a, b):
    b_set = set(b)
    return sorted(dict.fromkeys(x for x in a if x in b_set))


def fib(n):
    if n < 2:
        return n
    prev, cur = 0, 1
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
    return cur


def count_pairs(nums, target):
    seen = Counter()
    count = 0
    for x in nums:
        count += seen[target - x]
        seen[x] += 1
    return count


def dedupe_keep_order(items):
    return list(dict.fromkeys(items))
