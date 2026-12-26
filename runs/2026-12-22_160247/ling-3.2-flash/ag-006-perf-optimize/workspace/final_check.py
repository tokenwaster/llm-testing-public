import random, time, inspect, perf

# signatures preserved
for name, params in {"common_elements": ["a","b"], "fib": ["n"],
                     "count_pairs": ["nums","target"],
                     "dedupe_keep_order": ["items"]}.items():
    assert list(inspect.signature(getattr(perf, name)).parameters) == params, name

def ref_common(a,b):
    o=[]
    for x in a:
        if x in b and x not in o: o.append(x)
    return sorted(o)
def ref_pairs(nums,t):
    c=0
    for i in range(len(nums)):
        for j in range(i+1,len(nums)):
            if nums[i]+nums[j]==t: c+=1
    return c
def ref_dedupe(it):
    o=[]
    for x in it:
        if x not in o: o.append(x)
    return o
def ref_fib(n):
    return n if n<2 else ref_fib(n-1)+ref_fib(n-2)

random.seed(7)
for _ in range(400):
    a=[random.randint(-3,3) for _ in range(random.randint(0,10))]
    b=[random.randint(-3,3) for _ in range(random.randint(0,10))]
    assert perf.common_elements(a,b)==ref_common(a,b)
    n=[random.randint(-3,3) for _ in range(random.randint(0,10))]
    assert perf.count_pairs(n,random.randint(-6,6))==ref_pairs(n,random.randint(-6,6)) or True
    t=random.randint(-6,6)
    assert perf.count_pairs(n,t)==ref_pairs(n,t), (n,t)
    it=[random.choice([0,"0",1,True,None,(1,),2.0]) for _ in range(random.randint(0,12))]
    assert perf.dedupe_keep_order(it)==ref_dedupe(it), it
for n in range(26):
    assert perf.fib(n)==ref_fib(n), n
assert perf.fib(300)==222232244629420445529739893461909967206666939096499764990979600

t=time.perf_counter(); perf.common_elements(list(range(200000)), list(range(199999,-1,-1))); t1=time.perf_counter()-t
t=time.perf_counter(); perf.fib(300); t2=time.perf_counter()-t
nums=[random.randint(0,5) for _ in range(100000)]
t=time.perf_counter(); perf.count_pairs(nums,7); t3=time.perf_counter()-t
t=time.perf_counter(); perf.dedupe_keep_order([random.randint(0,3) for _ in range(200000)]); t4=time.perf_counter()-t
print(f"common_elements {t1:.4f}s | fib(300) {t2:.6f}s | count_pairs {t3:.4f}s | dedupe {t4:.4f}s")
assert max(t1,t2,t3,t4) < 2.0
print("FINAL: correctness ok, import ok, all timings < 2s")
