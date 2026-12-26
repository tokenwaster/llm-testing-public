import time, random
import perf

# correctness
assert perf.common_elements([1,2,3],[2,3,4]) == [2,3]
assert perf.common_elements([1,1,2],[1,1,3]) == [1]
assert perf.common_elements([], [1]) == []

assert perf.fib(0)==0 and perf.fib(1)==1 and perf.fib(10)==55 and perf.fib(20)==6765

assert perf.count_pairs([1,2,3,4,3], 6) == 2  # (2,4),(3,3)
assert perf.count_pairs([], 5) == 0
assert perf.count_pairs([1,1,1], 2) == 3

assert perf.dedupe_keep_order([1,2,1,3,2]) == [1,2,3]
assert perf.dedupe_keep_order([]) == []

print("correctness OK")

# timing
random.seed(0)
a = [random.randint(0,400000) for _ in range(200000)]
b = [random.randint(0,400000) for _ in range(200000)]
t=time.time(); perf.common_elements(a,b); dt=time.time()-t; print(f"common_elements: {dt:.3f}s"); assert dt<2

t=time.time(); r=perf.fib(300); dt=time.time()-t; print(f"fib(300)={str(r)[:20]}... {dt:.4f}s"); assert dt<2; assert r==222232244629420445529739893461909967206666939096499764990979600

nums=[random.randint(0,1000) for _ in range(100000)]
t=time.time(); perf.count_pairs(nums, 1000); dt=time.time()-t; print(f"count_pairs: {dt:.3f}s"); assert dt<2

items=[random.randint(0,100000) for _ in range(200000)]
t=time.time(); perf.dedupe_keep_order(items); dt=time.time()-t; print(f"dedupe: {dt:.3f}s"); assert dt<2

print("ALL PASS")
