def common_elements(a, b):
    try:
        other = set(b)
    except TypeError:
        other = b  # Unhashable values require equality-based membership.
    def shared():
        for x in a:
            try:
                present = x in other
            except TypeError:
                present = x in b
            if present:
                yield x

    return sorted(dedupe_keep_order(shared()))


def fib(n):
    if n < 2:
        return n
    previous, current = 0, 1
    for _ in range(1, n):
        previous, current = current, previous + current
    return current


def count_pairs(nums, target):
    seen = {}
    count = 0
    for value in nums:
        count += seen.get(target - value, 0)
        seen[value] = seen.get(value, 0) + 1
    return count


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        try:
            if x in seen:
                continue
            seen.add(x)
        except TypeError:
            if x in out:
                continue
        out.append(x)
    return out

