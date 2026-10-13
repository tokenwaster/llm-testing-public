import time, random
import perf

# Correctness
assert perf.common_elements([3,1,2,2],[2,3,5]) == [2,3]
assert perf.common_elements([], [1]) == []
assert perf.common_elements([1,1],[1,1]) == [1]
assert perf.fib(0)==0 and perf.fib(1)==1 and perf.fib(10)==55 and perf.fib(20)==6765
assert perf.count_pairs([1,2,3,4,3], 6) == 2  # (2,4),(3,3)
assert perf.count_pairs([], 5) == 0
assert perf.count_pairs([2,2,2], 4) == 3
assert perf.dedupe_keep_order([3,1,2,1,3]) == [3,1,2]
assert perf.dedupe_keep_order([]) == []

# unhashable fallback check (original semantics)
assert perf.dedupe_keep_order([[1],[2],[1]]) == [[1],[2]]

print("correctness OK")

# Timing
random.seed(0)
a = [random.randint(0,300000) for _ in range(200000)]
b = [random.randint(0,300000) for _ in range(200000)]
t=time.time(); perf.common_elements(a,b); d=time.time()-t; print(f"common_elements: {d:.3f}s"); assert d<2

t=time.time(); r=perf.fib(300); d=time.time()-t; print(f"fib(300): {d:.6f}s -> {str(r)[:20]}..."); assert d<2
# verify fib(300)
assert r == 222232244629420445529739893461909967206666939096499764990979600

nums=[random.randint(0,1000) for _ in range(100000)]
t=time.time(); perf.count_pairs(nums, 1000); d=time.time()-t; print(f"count_pairs: {d:.3f}s"); assert d<2

items=[random.randint(0,100000) for _ in range(200000)]
t=time.time(); perf.dedupe_keep_order(items); d=time.time()-t; print(f"dedupe: {d:.3f}s"); assert d<2

print("ALL PASS")
