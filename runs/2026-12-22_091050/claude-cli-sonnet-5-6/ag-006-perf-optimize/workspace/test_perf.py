import random
import time

from perf import common_elements, count_pairs, dedupe_keep_order, fib


def timed(name, fn, *args):
    start = time.perf_counter()
    result = fn(*args)
    elapsed = time.perf_counter() - start
    print(f'{name}: {elapsed:.3f}s')
    assert elapsed < 2
    return result


# correctness against brute force
for _ in range(500):
    a = [random.randint(-9, 9) for _ in range(random.randint(0, 30))]
    b = [random.randint(-9, 9) for _ in range(random.randint(0, 30))]
    t = random.randint(-18, 18)
    assert common_elements(a, b) == sorted(set(x for x in a if x in b))
    assert count_pairs(a, t) == sum(a[i] + a[j] == t for i in range(len(a)) for j in range(i + 1, len(a)))
    assert dedupe_keep_order(a) == [x for i, x in enumerate(a) if x not in a[:i]]

assert [fib(i) for i in range(10)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]

big = list(range(200_000))
assert timed('common_elements', common_elements, big, big[::-1]) == big
assert timed('fib', fib, 300) == 222232244629420445529739893461909967206666939096499764990979600
assert timed('count_pairs', count_pairs, [1] * 100_000, 2) == 100_000 * 99_999 // 2
assert timed('dedupe_keep_order', dedupe_keep_order, big) == big
print('OK')
