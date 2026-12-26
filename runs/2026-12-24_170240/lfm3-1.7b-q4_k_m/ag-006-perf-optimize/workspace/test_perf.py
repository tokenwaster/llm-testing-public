import perf

# common_elements
assert perf.common_elements([1,2,3], [2,3,4]) == [2,3]
assert perf.common_elements([5,6], [7,8]) == []
assert perf.common_elements([1,1,2], [1,2,2]) == [1,2]

# fib
assert perf.fib(0) == 0
assert perf.fib(1) == 1
assert perf.fib(2) == 1
assert perf.fib(3) == 2
assert perf.fib(4) == 3
assert perf.fib(5) == 5

# count_pairs
nums = [1,2,3,4]
target = 5
print("count_pairs([1,2,3,4],5) =", perf.count_pairs(nums, target))
assert perf.count_pairs(nums, target) == 2  # (1,4),(2,3)

# dedupe_keep_order
items = [1,2,1,3,2]
print("dedupe_keep_order =", perf.dedupe_keep_order(items))
assert perf.dedupe_keep_order(items) == [1,2,3]

print("All assertions passed.")
