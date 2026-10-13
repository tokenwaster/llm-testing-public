def common_elements(a, b):
    # Use set intersection for O(n+m) membership, then sort
    # Convert to set for fast membership; preserves correctness for duplicates
    set_b = set(b)
    # Intersection via iterating over smaller set to reduce work
    if len(a) > len(b):
        # iterate over b to reduce iterations
        smaller, larger = b, a
    else:
        smaller, larger = a, b
    # Actually we need intersection of both, order doesn't matter before sort
    # Use set for both
    set_a = set(a)
    set_b = set(b)
    # Intersection
    inter = set_a & set_b
    return sorted(inter)


def fib(n):
    if n < 0:
        raise ValueError("n must be non-negative")
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    seen = {}
    count = 0
    for num in nums:
        complement = target - num
        count += seen.get(complement, 0)
        seen[num] = seen.get(num, 0) + 1
    return count


def dedupe_keep_order(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
