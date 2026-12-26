import time, random
import perf

assert perf.common_elements([1,2,3,2],[2,3,4]) == [2,3]
assert perf.fib(0)==0 and perf.fib(1)==1 and perf.fib(10)==55
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600
assert perf.count_pairs([1,2,3,4,3],6) == 2
assert perf.dedupe_keep_order([1,2,1,3,2,4]) == [1,2,3,4]

random.seed(0)
a=[random.randint(0,10000) for _ in range(200000)]
b=[random.randint(0,10000) for _ in range(200000)]
t=time.time(); perf.common_elements(a,b); print('ce',time.time()-t)
t=time.time(); perf.fib(300); print('fib',time.time()-t)
nums=[random.randint(0,1000) for _ in range(100000)]
t=time.time(); perf.count_pairs(nums,500); print('cp',time.time()-t)
items=[random.randint(0,10000) for _ in range(200000)]
t=time.time(); perf.dedupe_keep_order(items); print('dk',time.time()-t)
print('OK')
