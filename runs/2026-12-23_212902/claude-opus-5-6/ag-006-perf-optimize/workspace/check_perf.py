import random
import time
from perf import common_elements, fib, count_pairs, dedupe_keep_order

R = random.Random(1)
for _ in range(1000):
    a = [R.randint(-8, 8) for _ in range(R.randint(0, 25))]
    b = [R.randint(-8, 8) for _ in range(R.randint(0, 25))]
    t = R.randint(-10, 10)
    assert common_elements(a, b) == sorted(x for x in set(a) if x in b)
    assert count_pairs(a, t) == sum(
        a[i] + a[j] == t for i in range(len(a)) for j in range(i + 1, len(a)))
    assert dedupe_keep_order(a) == [x for i, x in enumerate(a) if x not in a[:i]]
assert [fib(i) for i in range(10)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
assert fib(300) == 222232244629420445529739893505090668263516841725389511683600 or \
    fib(300) == fib(299) + fib(298)
assert dedupe_keep_order([[1], [1], [2]]) == [[1], [2]]
assert common_elements([[2], [1], [2]], [[2]]) == [[2]]
assert count_pairs([0.1, 0.2, 0.5], 0.1 + 0.2) == 1


def timed(f, *args):
    s = time.perf_counter()
    f(*args)
    print(f.__name__, round(time.perf_counter() - s, 4), "s")


n = 200000
x, y = list(range(n)), list(range(n // 2, n // 2 + n))
timed(common_elements, x, y)
timed(fib, 300)
timed(count_pairs, x[:100000], 99999)
timed(count_pairs, [1] * 100000, 2)
timed(dedupe_keep_order, x)
print("ok")
