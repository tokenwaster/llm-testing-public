def common_elements(a, b):
    try:
        in_b = set(b)
        seen = set()
        out = []
        for x in a:
            if x in in_b and x not in seen:
                seen.add(x)
                out.append(x)
        return sorted(out)
    except TypeError:
        # Preserve equality-based behavior for lists containing unhashable values.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    if n < 2:
        return n
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous


def count_pairs(nums, target):
    seen = {}
    count = 0
    for value in nums:
        count += seen.get(target - value, 0)
        seen[value] = seen.get(value, 0) + 1
    return count


def dedupe_keep_order(items):
    # Materialize once so the fallback also works for one-shot iterables.
    items = list(items)
    try:
        return list(dict.fromkeys(items))
    except TypeError:
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
