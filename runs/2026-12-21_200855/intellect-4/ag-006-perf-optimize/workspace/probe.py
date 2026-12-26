nan1 = float('nan')
nan2 = float('nan')
print("same obj nan in [nan1]:", nan1 in [nan1])
print("diff obj nan in [nan1]:", nan2 in [nan1])
s = {nan1}
print("diff obj nan in {nan1}:", nan2 in s)
print("nan in [nan1] via ==:", nan1 == nan1)

def dedupe_orig(items):
    out = []
    for x in items:
        if x not in out:
            out.append(x)
    return out
print("orig dedupe same-obj nan:", dedupe_orig([nan1, nan1, nan2]))
print("orig dedupe diff-obj nan:", dedupe_orig([nan2, nan1]))

def common_orig(a, b):
    out = []
    for x in a:
        if x in b and x not in out:
            out.append(x)
    return sorted(out)
print("orig common nan:", common_orig([nan1, 1], [1, nan1]))
print("orig common diff nan:", common_orig([nan2, 1], [1, nan1]))
print("orig common bool:", common_orig([True, 2], [1, 2]))
print("orig common mixed int/float:", common_orig([1, 2.0], [2, 1.0]))

def count_orig(nums, target):
    count = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                count += 1
    return count
print("orig count int/float mixed:", count_orig([1, 2.0], 3))
print("orig count big int float target:", count_orig([10**20, 5], 1e20))
print("orig count overflow:", end=" ")
try:
    print(count_orig([1e308, 1e308], 1e309))
except Exception as e:
    print("raises", type(e).__name__, e)
print("float add overflow:", 1e308 + 1e308)
