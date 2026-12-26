import random
import time
import sys
sys.path.insert(0, '.')
import perf


def common_elements_orig(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def fib_orig(n):
    if n < 2:
        return n
    return fib_orig(n - 1) + fib_orig(n - 2)


def count_pairs_orig(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count


def dedupe_orig(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


random.seed(0)
fails = 0

# common_elements random tests
for trial in range(200):
    a = [random.randint(-20, 20) for _ in range(random.randint(0, 40))]
    b = [random.randint(-20, 20) for _ in range(random.randint(0, 40))]
    if perf.common_elements(a, b) != common_elements_orig(a, b):
        fails += 1
        print("common_elements FAIL", a, b)
        break

# fib small
for n in range(0, 25):
    if perf.fib(n) != fib_orig(n):
        fails += 1
        print("fib FAIL", n)
        break
print("fib(300) =", perf.fib(300))

# count_pairs random tests
for trial in range(300):
    nums = [random.randint(-10, 10) for _ in range(random.randint(0, 25))]
    target = random.randint(-20, 20)
    if perf.count_pairs(nums, target) != count_pairs_orig(nums, target):
        fails += 1
        print("count_pairs FAIL", nums, target, perf.count_pairs(nums, target), count_pairs_orig(nums, target))
        break

# dedupe random tests
for trial in range(200):
    items = [random.randint(0, 8) for _ in range(random.randint(0, 40))]
    if perf.dedupe_keep_order(items) != dedupe_orig(items):
        fails += 1
        print("dedupe FAIL", items)
        break

# dedupe with strings
items = ['a', 'b', 'a', 'c', 'b', 'a']
assert perf.dedupe_keep_order(items) == dedupe_orig(items) == ['a', 'b', 'c']

# edge cases
assert perf.common_elements([], [1, 2]) == []
assert perf.common_elements([1, 1, 2], [2, 2, 1]) == [1, 2]
assert perf.fib(0) == 0 and perf.fib(1) == 1 and perf.fib(10) == 55
assert perf.count_pairs([1, 1, 1], 2) == 3
assert perf.count_pairs([], 5) == 0
assert perf.count_pairs([1, 2, 3], 7) == 0
assert perf.count_pairs([3, 3], 6) == 1
assert perf.dedupe_keep_order([]) == []
assert perf.dedupe_keep_order([5]) == [5]
print("edge cases ok, fails =", fails)
