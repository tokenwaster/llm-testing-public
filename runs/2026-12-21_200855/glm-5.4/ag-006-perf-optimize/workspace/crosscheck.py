import random
from collections import Counter
import perf

random.seed(7)
a = [random.randint(0, 300) for _ in range(1000)]
b = [random.randint(0, 300) for _ in range(1000)]
ref = sorted({x for x in a if x in b})
assert perf.common_elements(a, b) == ref

# independent reference: count ordered pairs (i != j) with sum == target, then /2
for target in (20, 0, 41, -5):
    nums = [random.randint(0, 40) for _ in range(1000)]
    c = Counter(nums)
    ordered = 0
    for v in c:
        comp = target - v
        if comp in c:
            if comp == v:
                ordered += c[v] * (c[v] - 1)
            else:
                ordered += c[v] * c[comp]
    assert ordered % 2 == 0
    assert perf.count_pairs(nums, target) == ordered // 2, target

print(perf.count_pairs([-3, 3, -3, 3, 0], 0))  # (-3,3) pairs: 4 -> 0+0 impossible
assert perf.count_pairs([-3, 3, -3, 3, 0], 0) == 4
assert perf.dedupe_keep_order(a) == list(dict.fromkeys(a))
print("cross-checks OK")
