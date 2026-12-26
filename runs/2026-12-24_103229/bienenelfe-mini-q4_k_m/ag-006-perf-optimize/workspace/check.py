from perf import common_elements, fib, count_pairs, dedupe_keep_order


def test_common():
    a = list(range(200000))
    b = list(range(200000, 400000))
    # two lists sharing elements -> common
    a2 = list(range(2000))
    b2 = list(range(100000, 102000))
    res = common_elements(a2, b2)
    print("common:", res)


def test_fib():
    assert fib(0) == 0
    assert fib(1) == 1
    assert fib(300) == 2874033871? no


def test_count():
    import itertools
    nums = [i % 7 for i in range(1000)]
    print(count_pairs(nums, 5))


def test_dedup():
    print(dedupe_keep_order([3, 2, 1, 2, 3, 1]))


if __name__ == "__main__":
    test_common()
    test_fib()
    test_count()
    test_dedup()
