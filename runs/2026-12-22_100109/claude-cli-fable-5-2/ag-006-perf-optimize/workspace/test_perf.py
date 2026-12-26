import random
import time

import perf


def slow_common(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def slow_fib(n):
    if n < 2:
        return n
    return slow_fib(n - 1) + slow_fib(n - 2)


def slow_pairs(nums, target):
    c = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                c += 1
    return c


def slow_dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


random.seed(1)
for _ in range(300):
    a = [random.randint(-20, 20) for _ in range(random.randint(0, 60))]
    b = [random.randint(-20, 20) for _ in range(random.randint(0, 60))]
    t = random.randint(-30, 30)
    assert perf.common_elements(a, b) == slow_common(a, b)
    assert perf.count_pairs(a, t) == slow_pairs(a, t)
    assert perf.dedupe_keep_order(a) == slow_dedupe(a)

for n in range(-2, 22):
    assert perf.fib(n) == slow_fib(n), n
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

# edge cases
assert perf.common_elements([], []) == []
assert perf.dedupe_keep_order([[1], [1], [2]]) == [[1], [2]]
assert perf.dedupe_keep_order(['b', 'a', 'b']) == ['b', 'a']
assert perf.count_pairs([0.1, 0.2, 0.3], 0.3) == slow_pairs([0.1, 0.2, 0.3], 0.3)
assert perf.count_pairs([], 5) == 0


def timed(label, fn, *args):
    t0 = time.perf_counter()
    fn(*args)
    dt = time.perf_counter() - t0
    print(f'{label}: {dt:.4f}s')
    assert dt < 2, label


a = [random.randint(0, 500000) for _ in range(200000)]
b = [random.randint(0, 500000) for _ in range(200000)]
timed('common_elements', perf.common_elements, a, b)
timed('fib(300)', perf.fib, 300)
nums = [random.randint(-1000, 1000) for _ in range(100000)]
timed('count_pairs', perf.count_pairs, nums, 10)
timed('dedupe unique', perf.dedupe_keep_order, list(range(200000)))
timed('dedupe dups', perf.dedupe_keep_order, a)
print('ALL OK')
