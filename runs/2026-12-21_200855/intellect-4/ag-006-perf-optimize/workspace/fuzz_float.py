import random
import sys
sys.path.insert(0, '.')
import perf

def count_orig(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count

random.seed(7)
bad = 0
checked = 0
for trial in range(3000):
    nums = [random.choice([0.1, 0.2, 0.3, 0.7, 1.0, 2.5, 0.05, 1e16, 1e16+2.0, 0.1+0.2]) for _ in range(random.randint(2, 12))]
    target = random.choice([0.3, 0.4, 0.5, 1.0, 2.0, 1e16, 3.0])
    m = perf.count_pairs(nums, target)
    o = count_orig(nums, target)
    checked += 1
    if m != o:
        bad += 1
        if bad <= 5:
            print("MISMATCH", nums, target, "mine", m, "orig", o)
print("checked", checked, "bad", bad)
