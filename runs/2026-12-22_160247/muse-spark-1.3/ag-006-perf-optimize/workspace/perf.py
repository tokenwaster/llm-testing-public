def common_elements(a, b):
    # Use set intersection for O(n+m) instead of O(n*m)
    return sorted(set(a) & set(b))


def fib(n):
    # Iterative / fast-doubling to avoid exponential recursion
    # Use fast doubling O(log n)
    if n < 2:
        return n
    def _fib_pair(k):
        if k == 0:
            return (0, 1)
        else:
            a, b = _fib_pair(k >> 1)
            c = a * ((b << 1) - a)
            d = a * a + b * b
            if k & 1:
                return (d, c + d)
            else:
                return (c, d)
    return _fib_pair(n)[0]


def count_pairs(nums, target):
    # Single-pass hashmap: O(n)
    from collections import Counter
    # Alternatively use freq map; count pairs via complement counting
    seen = {}
    count = 0
    for x in nums:
        need = target - x
        count += seen.get(need, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    # dict preserves insertion order, O(n)
    return list(dict.fromkeys(items))
