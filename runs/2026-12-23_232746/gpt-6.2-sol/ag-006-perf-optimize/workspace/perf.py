def common_elements(a, b):
    try:
        remaining = set(b)
        out = []
        for x in a:
            if x in remaining:
                out.append(x)
                remaining.remove(x)
    except TypeError:
        # Lists can also contain unhashable values.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
    return sorted(out)


def fib(n):
    if n < 2:
        return n
    previous, current = 0, 1
    for _ in range(1, n):
        previous, current = current, previous + current
    return current


def count_pairs(nums, target):
    if type(target) in (int, bool) and all(type(x) in (int, bool) for x in nums):
        seen = {}
        count = 0
        for x in nums:
            count += seen.get(target - x, 0)
            seen[x] = seen.get(x, 0) + 1
        return count

    # Complement lookup is not equivalent to addition for all types
    # (for example, floating-point sums can round to the target).
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count


def dedupe_keep_order(items):
    out = []
    seen = set()
    for x in items:
        if seen is not None:
            try:
                if x not in seen:
                    seen.add(x)
                    out.append(x)
                continue
            except TypeError:
                # Future items may compare equal to an unhashable item.
                seen = None
        if x not in out:
            out.append(x)
    return out
