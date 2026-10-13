import random, time, sys
sys.path.insert(0, 'workspace')
import perf
def ce(a,b):
    out=[]
    for x in a:
        if x in b and x not in out: out.append(x)
    return sorted(out)
def cp(n,t):
    return sum(1 for i in range(len(n)) for j in range(i+1,len(n)) if n[i]+n[j]==t)
def dd(it):
    o=[]
    for x in it:
        if x not in o: o.append(x)
    return o
for _ in range(300):
    a=[random.randint(-20,20) for _ in range(random.randint(0,40))]
    b=[random.randint(-20,20) for _ in range(random.randint(0,40))]
    t=random.randint(-10,10)
    assert perf.common_elements(a,b)==ce(a,b)
    assert perf.count_pairs(a,t)==cp(a,t)
    assert perf.dedupe_keep_order(a)==dd(a)
f=[0,1]
for i in range(2,301): f.append(f[-1]+f[-2])
assert all(perf.fib(i)==f[i] for i in range(301))
big=[random.randint(0,10**6) for _ in range(200000)]
big2=[random.randint(0,10**6) for _ in range(200000)]
for name,fn in [('ce',lambda:perf.common_elements(big,big2)),('fib',lambda:perf.fib(300)),('cp',lambda:perf.count_pairs(big[:100000],10**6)),('dd',lambda:perf.dedupe_keep_order(big))]:
    s=time.perf_counter(); fn(); print(name, round(time.perf_counter()-s,3))
print('ok')
