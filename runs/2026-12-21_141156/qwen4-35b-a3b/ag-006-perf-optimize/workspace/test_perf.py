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
    if n < 2:
        return n
    return ref_fib(n - 1) + ref_fib(n - 2)

def ref_count(nums, target):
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

random.seed(42)
for _ in range(50):
    a = [random.randint(-5, 15) for _ in range(random.randint(0, 60))]
    b = [random.randint(-5, 15) for _ in range(random.randint(0, 60))]
    assert perf.common_elements(a, b) == ref_common(a, b), "common mismatch"

assert all(perf.fib(i) == ref_fib(i) for i in range(30)), "fib small mismatch"

# iterative check up to 300
a_, b_ = 0, 1
for i in range(301):
    assert perf.fib(i) == a_, f"fib({i}) mismatch"
    a_, b_ = b_, a_ + b_

for _ in range(50):
    nums = [random.randint(-10, 10) for _ in range(random.randint(0, 40))]
    t = random.randint(-20, 20)
    assert perf.count_pairs(nums, t) == ref_count(nums, t), "count_pairs mismatch"

for _ in range(50):
    items = [random.randint(0, 8) for _ in range(random.randint(0, 50))]
    assert perf.dedupe_keep_order(items) == ref_dedupe(items), "dedupe mismatch"

print("correctness OK")

# --- Timing benchmarks ---
big_a = [random.randint(0, 10**6) for _ in range(200000)]
big_b = [random.randint(0, 10**6) for _ in range(200000)]

t0 = time.perf_counter(); perf.common_elements(big_a, big_b); t1 = time.perf_counter()
print(f"common_elements(200k): {t1-t0:.4f}s (budget 2s)")
assert t1 - t0 < 2

t0 = time.perf_counter(); r = perf.fib(300); t1 = time.perf_counter()
print(f"fib(300): {t1-t0:.6f}s -> {r}")
assert t1 - t0 < 2

nums = [random.randint(0, 5000) for _ in range(100000)]
t0 = time.perf_counter(); c = perf.count_pairs(nums, 5000); t1 = time.perf_counter()
print(f"count_pairs(100k, target=5000): {t1-t0:.4f}s count={c} (budget 2s)")
assert t1 - t0 < 2

items = [random.randint(0, 10**6) for _ in range(200000)]
t0 = time.perf_counter(); d = perf.dedupe_keep_order(items); t1 = time.perf_counter()
print(f"dedupe_keep_order(200k): {t1-t0:.4f}s -> {len(d)} unique (budget 2s)")
assert t1 - t0 < 2

# also test count_pairs with many matches (adversarial-ish density)
dense = [7] * 100000
assert perf.count_pairs(dense, 14) == 100000 * 99999 // 2
print("all timing budgets passed")