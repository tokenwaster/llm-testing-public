

def common_elements(a, b):
    try:
        return sorted(set(a).intersection(b))
    except TypeError:  # unhashable elements, e.g. nested lists
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    if n < 2:
        return n
    prev, cur = 0, 1
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
    return cur


def count_pairs(nums, target):
    count = 0
    seen = {}
    for x in nums:
        count += seen.get(target - x, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    try:
        return list(dict.fromkeys(items))
    except TypeError:  # unhashable items
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
