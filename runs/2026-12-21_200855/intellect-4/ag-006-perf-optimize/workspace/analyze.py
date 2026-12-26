import math
import sys
sys.path.insert(0, '.')

def count_orig(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count

nums = [0.7000000000000001 if False else 0.7, 0.3, 0.2, 0.3, 0.3, 0.7, 0.7, 0.1]
target = 1.0
print("orig:", count_orig(nums, target))
# find all pairs
pairs = []
for i in range(len(nums)):
    for j in range(i+1, len(nums)):
        if nums[i]+nums[j] == target:
            pairs.append((i, j, nums[i], nums[j], nums[i]+nums[j]))
print(pairs)

print()
print("0.1+0.3 =", 0.1+0.3, 0.1+0.3==1.0)
print("1.0-0.3 =", repr(1.0-0.3))
print("0.7+0.3 =", 0.7+0.3, 0.7+0.3==1.0)
print("1.0-0.7 =", repr(1.0-0.7))
print("0.2+0.7=", 0.2+0.7, 0.2+0.7==0.9000000000000001)
print("1.0-0.2=", repr(1.0-0.2))
print("0.1+0.2=",0.1+0.2)
