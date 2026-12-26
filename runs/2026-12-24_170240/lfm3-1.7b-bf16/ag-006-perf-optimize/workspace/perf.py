def common_elements(a, b):
    """Return sorted list of unique values appearing in both a and b."""
    return sorted(set(a) & set(b))


def fib(n):
    """Return nth Fibonacci number (fib(0)=0, fib(1)=1)."""
    if n < 0:
        raise ValueError("n must be non-negative")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def count_pairs(nums, target):
    """Count index pairs i<j with nums[i] + nums[j] == target."""
    freq = {}
    count = 0
    for num in nums:
        complement = target - num
        if complement in freq:
            count += freq[complement]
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
