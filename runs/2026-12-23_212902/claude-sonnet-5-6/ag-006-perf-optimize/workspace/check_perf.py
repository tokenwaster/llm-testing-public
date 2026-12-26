import random
import time
import perf


def brute_pairs(n, t):
    return sum(n[i] + n[j] == t for i in range(len(n)) for j in range(i + 1, len(n)))


for _ in range(500):
    a = [random.randint(-9, 9) for _ in range(random.randint(0, 30))]
    b = [random.randint(-9, 9) for _ in range(random.randint(0, 30))]
    t = random.randint(-18, 18)
    assert perf.common_elements(a, b) == sorted({x for x in a if x in b})
    assert perf.count_pairs(a, t) == brute_pairs(a, t)
    assert perf.dedupe_keep_order(a) == [x for i, x in enumerate(a) if x not in a[:i]]

assert [perf.fib(i) for i in range(11)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

big = list(range(200_000))
for name, f in [
    ("common", lambda: perf.common_elements(big, big[::-1])),
    ("fib", lambda: perf.fib(300)),
    ("pairs", lambda: perf.count_pairs(big[:100_000], 99_999)),
    ("dedupe", lambda: perf.dedupe_keep_order(big)),
]:
    start = time.perf_counter()
    f()
    print(name, f"{time.perf_counter() - start:.4f}s")
print("OK")
