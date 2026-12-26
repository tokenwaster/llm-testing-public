import sys
sys.path.insert(0, '.')
import perf

nan = float('nan')

def dedupe_orig(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out

def common_orig(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)

def count_orig(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count

# NaN dedupe
items = [nan, 1.0, nan, nan]
print("dedupe NaN mine:", perf.dedupe_keep_order(items))
print("dedupe NaN orig:", dedupe_orig(items))

# NaN common
print("common NaN mine:", perf.common_elements([nan, 1], [1, nan]))
print("common NaN orig:", common_orig([nan, 1], [1, nan]))

# unhashable items
print("dedupe lists mine:", perf.dedupe_keep_order([[1], [1], [2]]))
print("dedupe lists orig:", dedupe_orig([[1], [1], [2]]))

print("common lists mine:", perf.common_elements([[1],[2]], [[2],[3]]))
print("common lists orig:", common_orig([[1],[2]], [[2],[3]]))

print("count lists mine:", perf.count_pairs([[1],[2]], [3]))
print("count lists orig:", count_orig([[1],[2]], [3]))

# mixed hashable/unhashable
print("dedupe mixed mine:", perf.dedupe_keep_order([1, [1], 1, [1]]))
print("dedupe mixed orig:", dedupe_orig([1, [1], 1, [1]]))

# bool/int equality semantics
print("dedupe bool mine:", perf.dedupe_keep_order([True, 1, False, 0]))
print("dedupe bool orig:", dedupe_orig([True, 1, False, 0]))
print("common bool mine:", perf.common_elements([True, 2], [1, 2]))
print("common bool orig:", common_orig([True, 2], [1, 2]))

# floats target
print("count float mine:", perf.count_pairs([0.5, 0.5, 1.0], 1.0))
print("count float orig:", count_orig([0.5, 0.5, 1.0], 1.0))
