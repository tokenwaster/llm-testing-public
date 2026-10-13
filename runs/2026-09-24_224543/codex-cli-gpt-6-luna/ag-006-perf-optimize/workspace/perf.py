

def common_elements(a, b):
    # Sets make membership checks linear overall; the set intersection also
    # removes duplicates before sorting, matching the original result.
    return sorted(set(a).intersection(b))


def fib(n):
    if n < 2:
        return n
    # Iteration avoids the exponential repeated work of naive recursion.
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous


def count_pairs(nums, target):
    count = 0
    seen = {}
    for value in nums:
        count += seen.get(target - value, 0)
        seen[value] = seen.get(value, 0) + 1
    return count


def dedupe_keep_order(items):
    out = []
    seen = set()
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
