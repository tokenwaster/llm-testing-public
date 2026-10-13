

def common_elements(a, b):
    try:
        return sorted(set(a).intersection(b))
    except TypeError:
        out = []
        for value in a:
            if value in b and value not in out:
                out.append(value)
        return sorted(out)


def fib(n):
    if n < 2:
        return n
    if type(n) is not int:
        return fib(n - 1) + fib(n - 2)
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return previous


def count_pairs(nums, target):
    if type(target) is not int or any(type(value) is not int for value in nums):
        count = 0
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    count += 1
        return count

    seen = {}
    count = 0
    for value in nums:
        count += seen.get(target - value, 0)
        seen[value] = seen.get(value, 0) + 1
    return count


def dedupe_keep_order(items):
    try:
        return list(dict.fromkeys(items))
    except TypeError:
        out = []
        for value in items:
            if value not in out:
                out.append(value)
        return out
