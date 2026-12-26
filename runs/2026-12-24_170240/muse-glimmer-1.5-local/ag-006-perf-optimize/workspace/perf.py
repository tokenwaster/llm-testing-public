def common_elements(a, b):
    try:
        return sorted(set(a) & set(b))
    except TypeError:
        # Fallback for unhashable elements (preserves original behaviour).
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)


def fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    try:
        seen = {}
        count = 0
        for x in nums:
            count += seen.get(target - x, 0)
            seen[x] = seen.get(x, 0) + 1
        return count
    except TypeError:
        # Fallback for unhashable elements / non-numeric values.
        count = 0
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    count += 1
        return count


def dedupe_keep_order(items):
    try:
        seen = set()
        out = []
        for x in items:
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out
    except TypeError:
        # Fallback for unhashable elements.
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
