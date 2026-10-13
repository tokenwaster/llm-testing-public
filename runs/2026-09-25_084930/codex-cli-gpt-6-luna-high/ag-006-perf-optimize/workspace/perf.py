"""Small performance-sensitive utility functions."""


def common_elements(a, b):
    """Return sorted distinct values that occur in both lists."""
    try:
        in_b = set(b)
        seen = set()
        out = []
        for value in a:
            if value in in_b and value not in seen:
                seen.add(value)
                out.append(value)
        return sorted(out)
    except TypeError:
        # Preserve support for unhashable values, using equality as before.
        out = []
        for value in a:
            if value in b and value not in out:
                out.append(value)
        return sorted(out)


def fib(n):
    """Return the nth Fibonacci number (with fib(0)=0 and fib(1)=1)."""
    if n < 2:
        return n
    previous, current = 0, 1
    for _ in range(2, n + 1):
        previous, current = current, previous + current
    return current


def count_pairs(nums, target):
    """Count index pairs i < j whose values sum to target."""
    frequencies = {}
    count = 0
    try:
        for value in nums:
            count += frequencies.get(target - value, 0)
            frequencies[value] = frequencies.get(value, 0) + 1
        return count
    except TypeError:
        # Retain the original behavior for unusual, unhashable numeric types.
        count = 0
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    count += 1
        return count


def dedupe_keep_order(items):
    """Return the first occurrence of each item, preserving input order."""
    seen = set()
    out = []
    try:
        for item in items:
            if item not in seen:
                seen.add(item)
                out.append(item)
        return out
    except TypeError:
        # Preserve equality-based deduplication for unhashable items.
        out = []
        for item in items:
            if item not in out:
                out.append(item)
        return out
