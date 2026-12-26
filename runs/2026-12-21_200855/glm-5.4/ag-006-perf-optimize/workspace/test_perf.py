import random
import time
import perf


def ref_common(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)


def ref_fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def ref_pairs(nums, target):
    return sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums))
               if nums[i] + nums[j] == target)


def ref_dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out


class Uh:  # unhashable, int-like
    __hash__ = None

    def __init__(self, v):
        self.v = v

    def __add__(self, other):
        return self.v + (other.v if isinstance(other, Uh) else other)

    def __radd__(self, other):
        return other + self.v

    def __eq__(self, other):
        if isinstance(other, Uh):
            return self.v == other.v
        return NotImplemented

    def __lt__(self, other):
        return self.v < (other.v if isinstance(other, Uh) else other)


random.seed(0)
# --- correctness: common_elements ---
for _ in range(300):
    a = [random.randint(-5, 5) for _ in range(random.randint(0, 12))]
    b = [random.randint(-5, 5) for _ in range(random.randint(0, 12))]
    assert perf.common_elements(a, b) == ref_common(a, b), (a, b)
# unhashable inputs
assert perf.common_elements([[1], [2], 1], [[2], 3]) == ref_common([[1], [2], 1], [[2], 3])
assert perf.common_elements([], []) == []
assert perf.common_elements([1, 2, 2, 3], [3, 1]) == [1, 3]

# --- correctness: fib ---
for n in range(0, 60):
    assert perf.fib(n) == ref_fib(n), n
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600

# --- correctness: count_pairs ---
for _ in range(300):
    nums = [random.randint(-6, 6) for _ in range(random.randint(0, 14))]
    target = random.randint(-8, 8)
    assert perf.count_pairs(nums, target) == ref_pairs(nums, target), (nums, target)
assert perf.count_pairs([], 5) == 0
assert perf.count_pairs([1, 1, 1, 1], 2) == 6  # C(4,2)
assert perf.count_pairs([1, 2, 3], 4) == 1
assert perf.count_pairs([2, 2], 4) == 1
# unhashable fallback
uh = [Uh(1), Uh(2), Uh(3), Uh(-1)]
assert perf.count_pairs(uh, 3) == ref_pairs(uh, 3)
assert perf.count_pairs(uh, 0) == ref_pairs(uh, 0)
assert perf.count_pairs([0.5, 0.5], 1) == 1
assert perf.count_pairs([True, 1, 2], 3) == ref_pairs([True, 1, 2], 3)
assert perf.count_pairs([True, 0, 1], 1) == ref_pairs([True, 0, 1], 1)

# --- correctness: dedupe ---
for _ in range(200):
    items = [random.randint(-4, 4) for _ in range(random.randint(0, 12))]
    assert perf.dedupe_keep_order(items) == ref_dedupe(items), items
assert perf.dedupe_keep_order([[1], [1], 2, [1]]) == ref_dedupe([[1], [1], 2, [1]])
assert perf.dedupe_keep_order([Uh(1), Uh(1), Uh(2)]) == [Uh(1), Uh(2)]
assert perf.dedupe_keep_order([3, 1, 3, 2, 1]) == [3, 1, 2]
assert perf.dedupe_keep_order([]) == []

print("all correctness checks passed")

# --- timing ---
N = 200_000
a = [random.randint(0, 1_000_000) for _ in range(N)]
b = [random.randint(0, 1_000_000) for _ in range(N)]
t = time.perf_counter()
r1 = perf.common_elements(a, b)
print(f"common_elements: {time.perf_counter() - t:.3f}s ({len(r1)} elems)")

t = time.perf_counter()
f = perf.fib(300)
print(f"fib(300): {time.perf_counter() - t:.6f}s")

nums = [random.randint(-50, 50) for _ in range(100_000)]
t = time.perf_counter()
c = perf.count_pairs(nums, 0)
print(f"count_pairs: {time.perf_counter() - t:.3f}s (count={c})")

items = [random.randint(0, 5_000) for _ in range(N)]
t = time.perf_counter()
d = perf.dedupe_keep_order(items)
print(f"dedupe_keep_order: {time.perf_counter() - t:.3f}s ({len(d)} unique)")
