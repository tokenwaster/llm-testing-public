from perf import common_elements, fib, count_pairs, dedupe_keep_order

print("common:", sorted(common_elements([1,2,3], [2,3,4])))
print("fib10:", fib(10))
print("count_pairs:", count_pairs([1,2,3], 5))
print("dedupe:", dedupe_keep_order([1,2,2,1]))
