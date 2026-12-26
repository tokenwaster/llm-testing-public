"""Efficient implementations of the original performance-sensitive helpers."""


def common_elements(a, b):
    """Return the sorted, distinct values that occur in both iterables."""
    b_values = set(b)
    return sorted({x for x in a if x in b_values})


def fib(n):
    """Return the nth Fibonacci number using constant auxiliary space."""
    if n < 2:
        return n
    previous, current = 0, 1
    for _ in range(2, n + 1):
        previous, current = current, previous + current
    return current


def count_pairs(nums, target):
    """Count index pairs i < j whose values sum to target."""
    seen = {}
    count = 0
    for value in nums:
        count += seen.get(target - value, 0)
        seen[value] = seen.get(value, 0) + 1
    return count


def dedupe_keep_order(items):
    """Remove duplicates while preserving the order of first occurrence."""
    seen = set()
    out = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out
