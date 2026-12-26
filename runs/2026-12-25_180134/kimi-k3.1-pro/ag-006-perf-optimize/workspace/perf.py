def common_elements(a, b):
    """Return the sorted, unique values that occur in both inputs."""
    try:
        common = set(a).intersection(b)
    except TypeError:
        # Preserve support for unhashable values, as the original version did.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)
    return sorted(common)


def fib(n):
    """Return the nth Fibonacci number using iterative O(n) arithmetic."""
    if n < 2:
        return n

    previous, current = 0, 1
    for _ in range(n - 1):
        previous, current = current, previous + current
    return current


def count_pairs(nums, target):
    """Count index pairs i < j whose values add up to target."""
    try:
        seen = {}
        count = 0
        for value in nums:
            # Earlier occurrences of the complement each form one new pair.
            count += seen.get(target - value, 0)
            seen[value] = seen.get(value, 0) + 1
        return count
    except TypeError:
        # Retain the original behavior for non-numeric or unhashable values.
        count = 0
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    count += 1
        return count


def dedupe_keep_order(items):
    """Remove duplicates while retaining each value's first occurrence."""
    # Materializing also lets the unhashable fallback handle any iterable.
    items = list(items)
    try:
        out = []
        seen = set()
        for item in items:
            if item not in seen:
                seen.add(item)
                out.append(item)
        return out
    except TypeError:
        # Lists and other unhashable values use equality-based deduplication.
        out = []
        for item in items:
            if item not in out:
                out.append(item)
        return out
