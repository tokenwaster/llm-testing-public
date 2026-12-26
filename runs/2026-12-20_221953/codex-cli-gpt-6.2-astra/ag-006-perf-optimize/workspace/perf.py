def common_elements(a, b):
    try:
        members = set(b)
        return sorted(dict.fromkeys(x for x in a if x in members))
    except TypeError:
        return sorted(dedupe_keep_order([x for x in a if x in b]))


def fib(n):
    if n < 2:
        return n
    previous, current = 0, 1
    for _ in range(1, n):
        previous, current = current, previous + current
    return current


def count_pairs(nums, target):
    if type(target) is not int or any(type(x) is not int for x in nums):
        return sum(nums[i] + nums[j] == target
                   for i in range(len(nums)) for j in range(i + 1, len(nums)))

    seen = {}
    count = 0
    for x in nums:
        count += seen.get(target - x, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    seen = set()
    unhashable = []
    result = []
    for item in items:
        try:
            duplicate = item in seen
        except TypeError:
            if item not in result:
                unhashable.append(item)
                result.append(item)
        else:
            if not duplicate and item not in unhashable:
                seen.add(item)
                result.append(item)
    return result
