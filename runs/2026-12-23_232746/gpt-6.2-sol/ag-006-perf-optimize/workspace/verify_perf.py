from itertools import combinations
from random import Random
from time import perf_counter

from perf import common_elements, count_pairs, dedupe_keep_order, fib

rng = Random(0)
for _ in range(100):
    a = [rng.randrange(-8, 9) for _ in range(rng.randrange(30))]
    b = [rng.randrange(-8, 9) for _ in range(rng.randrange(30))]
    target = rng.randrange(-16, 17)
    assert common_elements(a, b) == sorted(set(a).intersection(b))
    assert count_pairs(a, target) == sum(x + y == target for x, y in combinations(a, 2))
    assert dedupe_keep_order(iter(a)) == list(dict.fromkeys(a))
assert common_elements([[3], [1], [3]], [[3], [1]]) == [[1], [3]]
assert dedupe_keep_order(iter([[1], [1], [2]])) == [[1], [2]]
assert count_pairs([1e20, 1.0], 1e20) == 1
assert [fib(i) for i in range(8)] == [0, 1, 1, 2, 3, 5, 8, 13]


def verify(fn, args, expected):
    start = perf_counter()
    actual = fn(*args)
    elapsed = perf_counter() - start
    assert actual == expected
    assert elapsed < 2, (fn.__name__, elapsed)
    print(f'{fn.__name__}: {elapsed:.6f} s')


verify(common_elements, (list(range(199999, -1, -1)), list(range(100000, 300000))), list(range(100000, 200000)))
verify(fib, (300,), 222232244629420445529739893461909967206666939096499764990979600)
verify(count_pairs, ([1] * 100000, 2), 100000 * 99999 // 2)
verify(dedupe_keep_order, (list(range(100000)) * 2,), list(range(100000)))
