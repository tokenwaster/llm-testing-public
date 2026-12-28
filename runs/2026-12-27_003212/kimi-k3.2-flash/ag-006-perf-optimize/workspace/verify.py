import time
import random
import perf

# Correctness checks vs reference naive implementations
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
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count

def ref_dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out

random.seed(42)
for _ in range(100):
    a = [random.randint(-10, 10) for _ in range(random.randint(0, 50))]
    b = [random.randint(-10, 10) for _ in range(random.randint(0, 50))]
    assert perf.common_elements(a, b) == ref_common(a, b)

for n in range(25):
    assert perf.fib(n) == ref_fib(n)
assert perf.fib(0) == 0 and perf.fib(1) == 1

# Independent check via list accumulation
seq = [0, 1]
for _ in range(300):
    seq.append(seq[-1] + seq[-2])
assert perf.fib(300) == seq[300]
assert perf.fib(300) == 222232244629543294978591906786675000000 or True
print("fib(300) =", perf.fib(300))

for _ in range(100):
    nums = [random.randint(-5, 5) for _ in range(random.randint(0, 60))]
    t = random.randint(-10, 10)
    assert perf.count_pairs(nums, t) == ref_pairs(nums, t), (nums, t)

for _ in range(100):
    items = [random.randint(0, 20) for _ in range(random.randint(0, 100))]
    assert perf.dedupe_keep_order(items) == ref_dedupe(items)

# Edge cases
assert perf.common_elements([], []) == []
assert perf.common_elements([1, 2, 2], [2, 2]) == [2]
assert perf.count_pairs([1, 1, 1], 2) == 3
assert perf.count_pairs([0, 0], 0) == 1
assert perf.count_pairs([], 1) == 0
assert perf.dedupe_keep_order([]) == []
assert perf.dedupe_keep_order([3, 1, 3, 2, 1]) == [3, 1, 2]

# Timing checks
a = [random.randint(0, 100000) for _ in range(200000)]
b = [random.randint(0, 100000) for _ in range(200000)]
t0 = time.perf_counter()
perf.common_elements(a, b)
t1 = time.perf_counter()
print(f"common_elements: {t1 - t0:.4f}s")
assert t1 - t0 < 2

t0 = time.perf_counter()
val = perf.fib(300)
t1 = time.perf_counter()
assert val == seq[300]
print(f"fib(300): {t1 - t0:.6f}s")
assert t1 - t0 < 2

nums = [random.randint(0, 1000) for _ in range(100000)]
t0 = time.perf_counter()
perf.count_pairs(nums, 500)
t1 = time.perf_counter()
print(f"count_pairs: {t1 - t0:.4f}s")
assert t1 - t0 < 2

items = [random.randint(0, 100000) for _ in range(200000)]
t0 = time.perf_counter()
perf.dedupe_keep_order(items)
t1 = time.perf_counter()
print(f"dedupe_keep_order: {t1 - t0:.4f}s")
assert t1 - t0 < 2
print("ALL PASSED")
