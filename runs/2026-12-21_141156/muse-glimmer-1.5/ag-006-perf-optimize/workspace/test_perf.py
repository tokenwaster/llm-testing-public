import time, random
from perf import common_elements, fib, count_pairs, dedupe_keep_order

assert common_elements([1,2,2,3,4],[2,4,5,2]) == [2,4]
assert common_elements([], [1]) == []
assert common_elements([3,1,2],[2,1]) == [1,2]
assert common_elements([[1],[2]], [[2],[3]]) == [[2]]
assert fib(0)==0 and fib(1)==1 and fib(2)==1 and fib(10)==55
assert fib(300) == 222232244629420445529739893461909967206666939096499764990979600
assert count_pairs([1,2,3,4,5],6)==2
assert count_pairs([1,1,1,1],2)==6
assert count_pairs([],5)==0
assert count_pairs([1,2,3],10)==0
assert dedupe_keep_order([3,1,3,2,1,4,2])==[3,1,2,4]
assert dedupe_keep_order([])==[]
assert dedupe_keep_order([[1],[2],[1],[3]])==[[1],[2],[3]]

random.seed(0)
a = [random.randint(0,1000000) for _ in range(200000)]
b = [random.randint(0,1000000) for _ in range(200000)]
t=time.perf_counter(); r=common_elements(a,b); print(f"common_elements 200k: {time.perf_counter()-t:.3f}s len={len(r)}")

t=time.perf_counter(); print("fib(300):", fib(300)); print(f"fib(300): {time.perf_counter()-t:.3f}s")

nums=[random.randint(0,1000) for _ in range(100000)]
t=time.perf_counter(); print("count_pairs:", count_pairs(nums,500)); print(f"count_pairs 100k: {time.perf_counter()-t:.3f}s")

items=[random.randint(0,100000) for _ in range(200000)]
t=time.perf_counter(); r=dedupe_keep_order(items); print(f"dedupe 200k: {time.perf_counter()-t:.3f}s len={len(r)}")
print("ALL OK")
