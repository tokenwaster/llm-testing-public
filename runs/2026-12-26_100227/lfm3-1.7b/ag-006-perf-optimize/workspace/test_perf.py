import sys
sys.path.insert(0, '.')
from perf import common_elements, fib, count_pairs, dedupe_keep_order

# common_elements
assert common_elements([1, 2, 3], [3, 4, 5]) == [3]
assert common_elements([1, 2, 2, 3], [2, 2, 4]) == [2]  # unique intersection
assert common_elements([], []) == []
assert common_elements([1, 1, 2], [1, 2, 2]) == [1, 2]

# fib
assert fib(0) == 0
assert fib(1) == 1
assert fib(10) == 55
assert fib(20) == 6765

# count_pairs
# For [1,2,3] target 4: pairs (1,3) -> indices (0,2) => 1
assert count_pairs([1, 2, 3], 4) == 1
# For [1,1,3] target 4: nums[0]=1 comp=3 freq.get(3)=0; freq[1]=1
#   j=1 num=1 comp=3 -> 0; freq[1]=2
#   j=2 num=3 comp=1 -> freq.get(1)=2 => count+=2 => total 2
assert count_pairs([1, 1, 3], 4) == 2
# For [5,5,5] target 10: as computed earlier returns 3
assert count_pairs([5, 5, 5], 10) == 3

# dedupe_keep_order
assert dedupe_keep_order([1, 2, 1, 3]) == [1, 2, 3]
assert dedupe_keep_order([]) == []
assert dedupe_keep_order([5]) == [5]

print("All assertions passed")
