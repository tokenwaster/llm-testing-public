"""Correctness (against the original algorithms) and timing checks."""
import random
import time
from collections import Counter
from fractions import Fraction
from decimal import Decimal

import perf


# ---- reference implementations (the original, slow algorithms) ----

def ref_common(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def ref_fib(n):
    if n < 2:
        return n
    return ref_fib(n - 1) + ref_fib(n - 2)


def ref_pairs(nums, target):
    c = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                c += 1
    return c


def ref_dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


def check(name, got, want):
    assert got == want, (name, got, want)


# ---- small randomized differential tests ----

rnd = random.Random(1234)
for _ in range(300):
    a = [rnd.randrange(-20, 20) for _ in range(rnd.randrange(0, 40))]
    b = [rnd.randrange(-20, 20) for _ in range(rnd.randrange(0, 40))]
    t = rnd.randrange(-20, 20)
    check('common', perf.common_elements(a, b), ref_common(a, b))
    check('dedupe', perf.dedupe_keep_order(a), ref_dedupe(a))
    check('pairs', perf.count_pairs(a, t), ref_pairs(a, t))

for _ in range(300):
    a = [rnd.randrange(-20, 20) for _ in range(rnd.randrange(0, 60))]
    t = rnd.randrange(-20, 20)
    check('pairs', perf.count_pairs(a, t), ref_pairs(a, t))

# floats, including rounding-sensitive values
for _ in range(200):
    a = [rnd.choice([0.1, 0.2, 0.3, 1e16, -1e16, 0.0, -0.0, 2.5, 5.0, 1.0])
         for _ in range(rnd.randrange(0, 100))]
    t = rnd.choice([0.3, 0.4, 0.5, 5.0, 1e16, 1.0])
    check('pairs-float', perf.count_pairs(a, t), ref_pairs(a, t))

# mixed numeric types
for _ in range(100):
    a = [rnd.choice([1, 2, 3, 1.0, 2.0, True, False, 3 + 0j])
         for _ in range(rnd.randrange(0, 60))]
    t = rnd.choice([2, 3, 4, 2.0, 4.0])
    check('pairs-mixed', perf.count_pairs(a, t), ref_pairs(a, t))

# strings / bytes / tuples / lists (non-commutative +)
for _ in range(100):
    a = [rnd.choice(['', 'a', 'b', 'ab', 'ba', 'aa']) for _ in range(rnd.randrange(0, 60))]
    t = rnd.choice(['', 'a', 'ab', 'ba', 'aa', 'aaa'])
    check('pairs-str', perf.count_pairs(a, t), ref_pairs(a, t))
check('pairs-bytes', perf.count_pairs([b'a', b'b', b''], b'ab'),
      ref_pairs([b'a', b'b', b''], b'ab'))
check('pairs-tuple', perf.count_pairs([(1,), (), (2,)], (1, 2)),
      ref_pairs([(1,), (), (2,)], (1, 2)))
check('pairs-list', perf.count_pairs([[1], [], [2]], [1, 2]),
      ref_pairs([[1], [], [2]], [1, 2]))

# custom classes / non commutative addition / weird objects
class Box:
    def __init__(self, s):
        self.s = s
    def __add__(self, other):
        return Box(self.s + '|' + other.s)
    def __eq__(self, other):
        return isinstance(other, Box) and self.s == other.s
    def __hash__(self):
        return hash(self.s)
    def __lt__(self, other):
        return self.s < other.s
    def __repr__(self):
        return f'Box({self.s!r})'

class Un:
    __hash__ = None
    def __init__(self, v):
        self.v = v
    def __eq__(self, other):
        return isinstance(other, Un) and self.v == other.v
    def __add__(self, other):
        return self.v + other.v
    def __lt__(self, other):
        return self.v < other.v

boxes = [Box(s) for s in ('a', 'b', 'a|b', '')] * 3
check('pairs-box', perf.count_pairs(boxes, Box('a|b')), ref_pairs(boxes, Box('a|b')))
check('common-box', perf.common_elements(boxes, boxes), ref_common(boxes, boxes))
check('dedupe-box', perf.dedupe_keep_order(boxes), ref_dedupe(boxes))

# Fraction / Decimal numeric types
fracs = [Fraction(1, 3), Fraction(2, 3), Fraction(1, 2)] * 3
check('pairs-frac', perf.count_pairs(fracs, Fraction(1, 1)),
      ref_pairs(fracs, Fraction(1, 1)))
decs = [Decimal('0.1'), Decimal('0.2'), Decimal('0.3')] * 3
check('pairs-dec', perf.count_pairs(decs, Decimal('0.3')),
      ref_pairs(decs, Decimal('0.3')))

# unhashable dedupe / common (only inputs the original handles cleanly)
for data in (
    [[1], [1], [2], [1, 2], [], []],
    [{1: 2}, {1: 2}, {2: 1}],
    [Un(1), Un(2), Un(1), 1, 2],
    [1, 1.0, True, [1], (1,), {1: 'a'}, frozenset({1})],
    [[[1]], {'a': [1]}, {1, 2}, (1, [2]), [1], (1, [2])],
):
    check('dedupe-unhash', perf.dedupe_keep_order(data), ref_dedupe(data))
for data in (
    [[1], [1], [2], [1, 2], [], []],
    [{'x': 1}, {'x': 1}, {'y': 2}],
    [Un(1), Un(2), Un(1)],
):
    check('common-unhash', perf.common_elements(data, data[::-1]),
          ref_common(data, data[::-1]))
for data, target in (
    ([Un(1), Un(2), Un(1), 1, 2], 3),
    ([[1], [1], [], [2]], [1, 2]),
    ([1, 1.0, True, 2], 3),
):
    check('pairs-unhash', perf.count_pairs(data, target), ref_pairs(data, target))

# fib
for n in range(0, 26):
    check('fib', perf.fib(n), ref_fib(n))
known = {30: 832040, 50: 12586269025, 100: 354224848179261915075,
         300: 222232244629420445529739893461909967206666939096499764990979600}
for n, want in known.items():
    check('fib-big', perf.fib(n), want)
check('fib-neg', perf.fib(-5), -5)
check('fib-bool', perf.fib(True), True)
for n in (-1.5, 0.5, 1.5, 2.5, 3.25, 4.75, Fraction(7, 2), Decimal('3.5')):
    check('fib-nonint', perf.fib(n), ref_fib(n))

# ---- large-input correctness against independent fast references ----

def fast_ref_pairs(nums, target):
    seen = Counter()
    total = 0
    for x in nums:
        total += seen[target - x]
        seen[x] += 1
    return total

def fast_ref_common(a, b):
    return sorted(set(a) & set(b))

def fast_ref_dedupe(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

big_a = [rnd.randrange(-50000, 50000) for _ in range(200000)]
big_b = [rnd.randrange(-50000, 50000) for _ in range(200000)]
check('big-common', perf.common_elements(big_a, big_b),
      fast_ref_common(big_a, big_b))
check('big-dedupe', perf.dedupe_keep_order(big_a), fast_ref_dedupe(big_a))
big_nums = [rnd.randrange(-1000, 1000) for _ in range(100000)]
check('big-pairs', perf.count_pairs(big_nums, 37), fast_ref_pairs(big_nums, 37))
check('big-pairs-all-equal', perf.count_pairs([5] * 100000, 10), 100000 * 99999 // 2)
check('big-pairs-none', perf.count_pairs(big_nums, 10 ** 9), 0)

# large non-integer / sequence / mismatched-type cases
big_f = [float(rnd.randrange(-100, 100)) for _ in range(20000)]
check('big-pairs-float', perf.count_pairs(big_f, 3.0), fast_ref_pairs(big_f, 3.0))
big_s = [rnd.choice(['a', 'b', 'ab', '', 'c']) for _ in range(20000)]
ref_total = 0
c = Counter()
for x in big_s:
    for y in c:
        if y + x == 'ab':
            ref_total += c[y]
    c[x] += 1
check('big-pairs-str', perf.count_pairs(big_s, 'ab'), ref_total)
check('big-pairs-mismatch-str', perf.count_pairs(range(20000), 'abc'), 0)
check('big-pairs-mismatch-int', perf.count_pairs(big_s, 5), 0)
check('big-dedupe-str', perf.dedupe_keep_order(big_s), fast_ref_dedupe(big_s))
check('big-common-str', perf.common_elements(big_s, big_s[:500]),
      fast_ref_common(big_s, big_s[:500]))

# ---- timings ----
def timed(label, fn, budget=2.0):
    start = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - start
    print(f'{label:24s} {elapsed:.4f}s   (budget {budget}s)')
    assert elapsed < budget, label
    return result

timed('common_elements 200k', lambda: perf.common_elements(big_a, big_b))
timed('fib(300)', lambda: perf.fib(300))
timed('count_pairs 100k', lambda: perf.count_pairs(big_nums, 37))
timed('dedupe 200k', lambda: perf.dedupe_keep_order(big_a))
timed('count_pairs large floats', lambda: perf.count_pairs(big_f, 3.0))
timed('count_pairs large strings', lambda: perf.count_pairs(big_s, 'ab'))

print('ALL TESTS PASSED')
