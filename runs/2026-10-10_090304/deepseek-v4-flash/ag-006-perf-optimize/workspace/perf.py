def common_elements(a, b):
    return sorted(set(a) & set(b))


def fib(n):
    # Fast doubling: fib(k) in O(log n)
    def _fib(k):
        if k == 0:
            return (0, 1)
        a, b = _fib(k >> 1)
        c = a * ((b << 1) - a)
        d = a * a + b * b
        if k & 1:
            return (d, c + d)
        return (c, d)

    if n < 0:
        raise ValueError("n must be >= 0")
    return _fib(n)[0]


def count_pairs(nums, target):
    count = 0
    seen = {}
    for x in nums:
        count += seen.get(target - x, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    seen = set()
    out = []
    add = out.append
    for x in items:
        if x not in seen:
            seen.add(x)
            add(x)
    return out
