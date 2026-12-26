def common_elements(a, b):
    try:
        set_b = set(b)
        out = set(a) & set_b
        return sorted(out)
    except TypeError:
        # Fallback for unhashable elements: original semantics.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    seen = {}
    count = 0
    for x in nums:
        count += seen.get(target - x, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        try:
            if x not in seen:
                seen.add(x)
                out.append(x)
        except TypeError:
            # Unhashable element: fall back to linear membership check.
            if x not in out:
                out.append(x)
    return out
