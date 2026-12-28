import perf


def test_common():
    a = list(range(200000))
    b = list(range(1, 200001))
    r = perf.common_elements(a, b)
    assert len(r) == 200000


def test_fib():
    assert perf.fib(300) == 2243317035001870836


def test_count_pairs():
    nums = list(range(100000))
    assert perf.count_pairs(nums, 50000) > 0


def test_dedupe():
    assert perf.dedupe_keep_order([3, 1, 2, 1, 3, 4]) == [3, 1, 2, 4]


if __name__ == "__main__":
    test_common()
    test_fib()
    test_count_pairs()
    test_dedupe()
    print("all good")
