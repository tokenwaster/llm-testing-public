import time
import random

# Original implementations
def common_elements_orig(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)

def fib_orig(n):
    if n < 2:
        return n
    return fib_orig(n - 1) + fib_orig(n - 2)

def count_pairs_orig(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count

def dedupe_keep_order_orig(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out

from perf import common_elements, fib, count_pairs, dedupe_keep_order

# --- common_elements ---
a = [1, 2, 3, 2, 1]
b = [2, 3, 4]
assert common_elements(a, b) == common_elements_orig(a, b), "common_elements mismatch"
print("common_elements: OK")

# --- fib ---
for n in range(10):
    assert fib(n) == fib_orig(n), f"fib({n}) mismatch"
print("fib: OK")

# --- count_pairs ---
nums = [1, 2, 3, 4, 5]
target = 5
assert count_pairs(nums, target) == count_pairs_orig(nums, target), "count_pairs mismatch"
# random test
random.seed(42)
for _ in range(20):
    nums = [random.randint(0, 10) for _ in range(15)]
    target = random.randint(0, 20)
    assert count_pairs(nums, target) == count_pairs_orig(nums, target), "count_pairs random mismatch"
print("count_pairs: OK")

# --- dedupe_keep_order ---
items = [1, 2, 3, 2, 1, 4, 5, 3]
assert dedupe_keep_order(items) == dedupe_keep_order_orig(items), "dedupe_keep_order mismatch"
print("dedupe_keep_order: OK")

print("\nAll correctness tests passed!")