from perf import common_elements, fib, count_pairs, dedupe_keep_order


def test_common_elements():
    # two 200k lists no overlap
    a = list(range(200000))
    b = list(range(200000, 400000))
    r = common_elements(a, b)
    assert r == []
    # overlap
    a = list(range(20000))
    b = list(range(10000, 30000))
    r = common_elements(a, b)
    assert sorted(r) == list(range(10000, 20000))
    print("common_elements ok", len(r))


def test_fib():
    assert fib(0) == 0
    assert fib(1) == 1
    assert fib(2) == 1
    assert fib(3) == 2
    assert fib(4) == 3
    assert fib(100) < 10**30
    print("fib ok", fib(300))


def test_count_pairs():
    nums = [1, 2, 3, 4, 5, 6]
    assert count_pairs(nums, 7) == 3  # 1+6, 2+5, 3+4
    nums = [2, 2, 2]
    assert count_pairs(nums, 4) == 3
    # random brute force verify for moderate
    import random
    random.seed(0)
    for _ in range(100):
        n = random.randint(1, 100)
        nums = [random.randint(0, 100) for _ in range(n)]
        exp = sum(1 for i in range(n) for j in range(i + 1, n) if nums[i] + nums[j] == 5)
        got = count_pairs(nums, 5)
        assert exp == got, (exp, got)
    print("count_pairs ok")


def test_dedupe():
    assert dedupe_keep_order([1, 2, 1, 3, 2]) == [1, 2, 3]
    assert dedupe_keep_order([]) == []
    assert dedupe_keep_order([5]) == [5]
    assert dedupe_keep_order([5, 5, 5]) == [5]
    print("dedupe ok")


if __name__ == "__main__":
    test_common_elements()
    test_fib()
    test_count_pairs()
    test_dedupe()
    print("all tests passed")
