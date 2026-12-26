def common_elements(a, b):
    """Return sorted list of unique values appearing in both a and b."""
    return sorted(set(a) & set(b))


def fib(n):
    """Fast doubling Fibonacci: returns F(n)."""
    def helper(k):
        if k == 0:
            return (0, 1)
        else:
            a, b = helper(k // 2)
            c = a * ((b << 1) - a)   # F(2k) = F(k) * [2*F(k+1) – F(k)]
            d = a * a + b * b         # F(2k+1) = F(k)^2 + F(k+1)^2
            if k % 2 == 0:
                return (c, d)
            else:
                return (d, c + d)
    return helper(n)[0]


def count_pairs(nums, target):
    """Count index pairs i < j with nums[i] + nums[j] == target."""
    freq = {}
    count = 0
    for num in nums:
        complement = target - num
        count += freq.get(complement, 0)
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
