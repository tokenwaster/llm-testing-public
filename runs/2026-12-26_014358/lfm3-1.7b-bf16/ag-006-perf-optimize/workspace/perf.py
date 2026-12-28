from collections import Counter


def common_elements(a, b):
    """Return sorted list of values that appear in both a and b."""
    return sorted(set(a) & set(b))


def fib(n):
    """Return the nth Fibonacci number (fib(0)=0, fib(1)=1)."""
    def _fib_pair(k):
        if k == 0:
            return (0, 1)
        else:
            a, b = _fib_pair(k // 2)
            c = a * ((b << 1) - a)
            d = a * a + b * b
            if k & 1:
                return (d, c + d)
            else:
                return (c, d)
    return _fib_pair(n)[0]


def count_pairs(nums, target):
    """Return number of index pairs i<j with nums[i] + nums[j] == target."""
    cnt = Counter(nums)
    total = 0
    for v in list(cnt.keys()):
        comp = target - v
        if comp not in cnt:
            continue
        if comp == v:
            total += cnt[v] * (cnt[v] - 1) // 2
        elif comp > v:
            total += cnt[v] * cnt[comp]
    return total


def dedupe_keep_order(items):
    """Remove duplicates from items, preserving first-seen order."""
    out = []
    seen = set()
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
