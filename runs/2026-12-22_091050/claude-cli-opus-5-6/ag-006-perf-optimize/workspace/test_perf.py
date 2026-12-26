import random
import time

from perf import common_elements, count_pairs, dedupe_keep_order, fib


def slow_common(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def slow_fib(n):
    return n if n < 2 else slow_fib(n - 1) + slow_fib(n - 2)


def slow_pairs(nums, target):
    return sum(
        nums[i] + nums[j] == target
        for i in range(len(nums))
        for j in range(i + 1, len(nums))
    )


def slow_dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


rng = random.Random(0)
for _ in range(500):
    a = [rng.randint(-10, 10) for _ in range(rng.randint(0, 30))]
    b = [rng.randint(-10, 10) for _ in range(rng.randint(0, 30))]
    t = rng.randint(-20, 20)
    assert common_elements(a, b) == slow_common(a, b)
    assert count_pairs(a, t) == slow_pairs(a, t)
    assert dedupe_keep_order(a) == slow_dedupe(a)
for n in range(-2, 21):
    assert fib(n) == slow_fib(n)
print('correctness ok')


def timed(name, fn, *args):
    start = time.perf_counter()
    fn(*args)
    elapsed = time.perf_counter() - start
    print(f'{name}: {elapsed:.4f}s')
    assert elapsed < 2


timed('common_elements', common_elements, list(range(200000)), list(range(100000, 300000)))
timed('fib', fib, 300)
timed('count_pairs', count_pairs, [rng.randint(0, 1000) for _ in range(100000)], 1000)
timed('count_pairs distinct', count_pairs, list(range(100000)), 99999)
timed('dedupe_keep_order', dedupe_keep_order, list(range(200000)))
print('all ok')
