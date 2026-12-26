def common_elements(a, b):
    """Return sorted list of values appearing in both a and b."""
    return sorted(set(a) & set(b))


def fib(n):
    """Return nth Fibonacci number (fib(0)=0, fib(1)=1)."""
    if n < 0:
        raise ValueError("n must be non-negative")
    def _fib(k):
        if k == 0:
            return (0, 1)
        else:
            a, b = _fib(k >> 1)
            c = a * ((b << 1) - a)   # F(2m) = F(m)*(2*F(m+1)-F(m))
            d = a * a + b * b         # F(2m+1) = F(m)^2 + F(m+1)^2
            if k & 1:
                return (d, c + d)
            else:
                return (c, d)
    return _fib(n)[0]


def count_pairs(nums, target):
    """Count index pairs i<j with nums[i] + nums[j] == target."""
    freq = {}
    count = 0
    for num in nums:
        need = target - num
        count += freq.get(need, 0)
        freq[num] = freq.get(num, 0) + 1
    return count


def dedupe_keep_order(items):
    """Remove duplicates preserving first-seen order."""
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
