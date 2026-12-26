import random, time
import perf

# Correctness vs reference implementations
def ref_common(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)

def ref_fib(n):
    if n < 2: return n
    return ref_fib(n-1) + ref_fib(n-2)

def ref_pairs(nums, t):
    return sum(1 for i in range(len(nums)) for j in range(i+1, len(nums)) if nums[i]+nums[j]==t)

def ref_dedupe(items):
    out = []
    for x in items:
        if x not in out: out.append(x)
    return out

random.seed(0)
for _ in range(50):
    a = [random.randint(-20, 20) for _ in range(random.randint(0, 60))]
    b = [random.randint(-20, 20) for _ in range(random.randint(0, 60))]
    assert perf.common_elements(a, b) == ref_common(a, b)
    t = random.randint(-40, 40)
    assert perf.count_pairs(a, t) == ref_pairs(a, t)
    assert perf.dedupe_keep_order(a) == ref_dedupe(a)
for n in range(25):
    assert perf.fib(n) == ref_fib(n)

# mixed hashability / equality edge cases
assert perf.dedupe_keep_order([1, 1.0, True, '1', [1], [1], 2]) == ref_dedupe([1, 1.0, True, '1', [1], [1], 2])
assert perf.common_elements([[1], [2], [1]], [[1], [3]]) == ref_common([[1], [2], [1]], [[1], [3]])
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600
print("correctness OK")

# Timing
N = 200000
a = [random.randint(0, 100000) for _ in range(N)]
b = [random.randint(0, 100000) for _ in range(N)]
t0 = time.perf_counter(); perf.common_elements(a, b); print("common_elements:", time.perf_counter()-t0)
t0 = time.perf_counter(); perf.fib(300); print("fib(300):", time.perf_counter()-t0)
nums = [random.randint(0, 1000) for _ in range(100000)]
t0 = time.perf_counter(); perf.count_pairs(nums, 1000); print("count_pairs:", time.perf_counter()-t0)
t0 = time.perf_counter(); perf.dedupe_keep_order(a); print("dedupe:", time.perf_counter()-t0)
