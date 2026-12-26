from time import perf_counter
from perf import common_elements, fib, count_pairs, dedupe_keep_order

assert common_elements([3, 2, 2, 1], [2, 2, 3]) == [2, 3]
assert common_elements([[2], [1], [2]], [[2]]) == [[2]]
assert dedupe_keep_order([[1], 2, [1], 3, 2]) == [[1], 2, 3]
assert [fib(i) for i in range(7)] == [0, 1, 1, 2, 3, 5, 8]
assert count_pairs([-1, 0, 0, 1, 1], 0) == 3
assert count_pairs([1]*100000, 2) == 4999950000

def check(fn, args, expected):
    start = perf_counter()
    result = fn(*args)
    elapsed = perf_counter() - start
    assert result == expected
    print(fn.__name__, elapsed)
    assert elapsed < 2

a = list(range(200000))
check(common_elements, (a, list(range(100000, 300000))), a[100000:])
check(fib, (300,), 222232244629420445529739893461909967206666939096499764990979600)
check(count_pairs, (a[:100000], 99999), 50000)
check(dedupe_keep_order, (a,), a)
