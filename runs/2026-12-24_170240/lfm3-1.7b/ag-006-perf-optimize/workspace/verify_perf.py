import perf

# common_elements
a = list(range(200_000))
b = list(range(200_000, 400_000))  # overlapping values exist
res = perf.common_elements(a, b)
print("common_elements length:", len(res))

# fib(300)
f = perf.fib(300)
print("fib(300) =", f)

# count_pairs on 100k elements (small sample for speed)
nums = [1] * 50 + [-2] * 50
target = 0
c = perf.count_pairs(nums, target)
print("count_pairs small:", c)

# dedupe_keep_order on 200k items (reuse list of ints)
items = list(range(200_000))
d = perf.dedupe_keep_order(items)
print("dedupe length:", len(d))
