def common_elements(a, b):
    try:
        return sorted(set(a) & set(b))
    except TypeError:
        # Fallback for unhashable elements (preserves original semantics)
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    # Fast doubling: O(log n)
    def _fib_pair(k):
        if k == 0:
            return (0, 1)
        a, b = _fib_pair(k >> 1)
        c = a * ((b << 1) - a)
        d = a * a + b * b
        if k & 1:
            return (d, c + d)
        return (c, d)
    return _fib_pair(n)[0]


def count_pairs(nums, target):
    freq = {}
    count = 0
    for x in nums:
        count += freq.get(target - x, 0)
        freq[x] = freq.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    try:
        return list(dict.fromkeys(items))
    except TypeError:
        # Fallback for unhashable elements
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
