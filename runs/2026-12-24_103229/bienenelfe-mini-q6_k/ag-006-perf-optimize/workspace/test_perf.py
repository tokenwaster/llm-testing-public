from perf import common_elements, fib, count_pairs, dedupe_keep_order

assert common_elements([1, 2, 3], [3, 4, 2]) == [2, 3]
assert fib(0) == 0
assert fib(1) == 1
assert fib(2) == 1
assert fib(3) == 2
assert fib(10) == 55
assert fib(300) > 1000000000000  # large
print("All ok")
