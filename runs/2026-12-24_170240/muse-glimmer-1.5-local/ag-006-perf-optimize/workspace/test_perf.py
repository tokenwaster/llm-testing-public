import time, random
from perf import common_elements, fib, count_pairs, dedupe_keep_order

# --- correctness ---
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

def ref_pairs(nums, t):
    c = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == t:
                c += 1
    return c

def ref_dedupe(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out

random.seed(42)
for _ in range(200):
    a = [random.randint(-5, 5) for _ in range(random.randint(0, 20))]
    b = [random.randint(-5, 5) for _ in range(random.randint(0, 20))]
    assert common_elements(a, b) == ref_common(a, b), (a, b)
    nums = [random.randint(-5, 5) for _ in range(random.randint(0, 20))]
    t = random.randint(-8, 8)
    assert count_pairs(nums, t) == ref_pairs(nums, t), (nums, t)
    items = [random.randint(-3, 3) for _ in range(random.randint(0, 25))]
    assert dedupe_keep_order(items) == ref_dedupe(items), items

for n in range(0, 21):
    assert fib(n) == ref_fib(n), n
assert fib(10) == 55 and fib(20) == 6765 and fib(30) == 832040

# edge cases
assert common_elements([], []) == []
assert common_elements([1, 1, 2], [2, 3]) == [2]
assert common_elements([[1], [2]], [[2]]) == [[2]]  # unhashable fallback
assert count_pairs([], 5) == 0
assert count_pairs([1, 1, 1], 2) == 3
assert dedupe_keep_order([]) == []
assert dedupe_keep_order([[1], [1], [2]]) == [[1], [2]]  # unhashable fallback
print("correctness OK")

# --- timing ---
t0 = time.time(); common_elements(list(range(200_000)), list(range(100_000, 300_000))); print(f"common_elements: {time.time()-t0:.3f}s")
t0 = time.time(); assert fib(300) == 222232244629420445529739893461909967206666939096499764990979600; print(f"fib(300): {time.time()-t0:.3f}s")
nums = [random.randint(0, 10**6) for _ in range(100_000)]
t0 = time.time(); count_pairs(nums, 500_000); print(f"count_pairs: {time.time()-t0:.3f}s")
items = [random.randint(0, 1000) for _ in range(200_000)]
t0 = time.time(); dedupe_keep_order(items); print(f"dedupe_keep_order: {time.time()-t0:.3f}s")
print("all done")
