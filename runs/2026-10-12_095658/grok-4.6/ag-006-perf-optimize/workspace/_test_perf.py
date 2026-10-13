from perf import common_elements, fib, count_pairs, dedupe_keep_order

assert common_elements([3, 1, 2, 2], [2, 4, 1]) == [1, 2]
assert common_elements([], [1]) == []
assert common_elements([1, 1, 1], [1, 1]) == [1]

assert fib(0) == 0
assert fib(1) == 1
assert fib(2) == 1
assert fib(10) == 55
assert fib(30) == 832040

assert count_pairs([1, 2, 3, 4], 5) == 2  # 1+4, 2+3
assert count_pairs([1, 1, 1], 2) == 3
assert count_pairs([], 1) == 0
assert count_pairs([1, 5, 3, 3, 3], 6) == 4  # 1+5 and C(3,2)=3 pairs of 3+3

assert dedupe_keep_order([1, 2, 1, 3, 2]) == [1, 2, 3]
assert dedupe_keep_order([]) == []
assert dedupe_keep_order(["a", "b", "a"]) == ["a", "b"]

print("all ok")
