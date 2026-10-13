import perf
import random, time

def test_common():
    a = list(range(200000))
    b = list(range(100000, 300000))
    start = time.time()
    res = perf.common_elements(a, b)
    elapsed = time.time() - start
    print("common_elements time", elapsed)
    # check first few
    assert res[:5] == list(range(100000, 100005))
    assert res[-1] == 199999
    print("common_elements ok")

def test_fib():
    start = time.time()
    v = perf.fib(300)
    elapsed = time.time() - start
    print("fib(300) time", elapsed, "value digits", len(str(v)))
    # known fib 300 = 224... let's just check small
    assert perf.fib(0) == 0
    assert perf.fib(1) == 1
    assert perf.fib(10) == 55
    print("fib ok")

def test_count_pairs():
    nums = [random.randint(-1000, 1000) for _ in range(100000)]
    target = 0
    start = time.time()
    c = perf.count_pairs(nums, target)
    elapsed = time.time() - start
    print("count_pairs time", elapsed)
    # brute for small subset
    small = nums[:200]
    # brute
    brute = 0
    for i in range(len(small)):
        for j in range(i+1, len(small)):
            if small[i] + small[j] == target:
                brute += 1
    assert perf.count_pairs(small, target) == brute
    print("count_pairs ok")

def test_dedupe():
    items = [random.randint(0, 1000) for _ in range(200000)]
    start = time.time()
    res = perf.dedupe_keep_order(items)
    elapsed = time.time() - start
    print("dedupe_keep_order time", elapsed)
    # check properties
    assert len(res) == len(set(res))
    # first occurrence preserved
    seen = set()
    for x in items:
        if x not in seen:
            seen.add(x)
            assert res.pop(0) == x
    print("dedupe ok")

if __name__ == "__main__":
    test_common()
    test_fib()
    test_count_pairs()
    test_dedupe()
