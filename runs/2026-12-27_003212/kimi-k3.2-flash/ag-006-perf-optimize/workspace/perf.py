

def common_elements(a, b):
    return sorted(set(a) & set(b))


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def count_pairs(nums, target):
    counts = {}
    count = 0
    get = counts.get
    for x in nums:
        count += get(target - x, 0)
        counts[x] = get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    return list(dict.fromkeys(items))
