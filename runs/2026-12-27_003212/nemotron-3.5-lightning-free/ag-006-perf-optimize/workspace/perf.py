def common_elements(a, b):
    """sorted list of values appearing in both lists"""
    return sorted(set(a) & set(b))


def fib(n):
    """nth Fibonacci number (fib(0)=0, fib(1)=1)"""
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    """number of index pairs i<j with nums[i]+nums[j] == target"""
    count = 0
    seen = {}
    for num in nums:
        complement = target - num
        if complement in seen:
            count += seen[complement]
        seen[num] = seen.get(num, 0) + 1
    return count


def dedupe_keep_order(items):
    """remove duplicates, preserving first-seen order"""
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out