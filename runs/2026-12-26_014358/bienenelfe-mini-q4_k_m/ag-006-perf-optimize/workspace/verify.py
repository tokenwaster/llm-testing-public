import perf


def test_fib():
    assert perf.fib(0) == 0
    assert perf.fib(1) == 1
    assert perf.fib(2) == 1
    assert perf.fib(3) == 2
    assert perf.fib(5) == 5
    assert perf.fib(10) == 55
    print("fib ok")


def test_count_pairs():
    nums = [1, 2, 3, 4, 5, 6]
    assert perf.count_pairs(nums, 7) == 3  # (1,6),(2,5),(3,4)
    print("count_pairs ok")


def test_dedupe():
    assert perf.dedupe_keep_order([3, 1, 2, 1, 3, 4]) == [3, 1, 2, 4]
    print("dedupe ok")


def test_common():
    # correct values
    a = [1, 2, 2, 3, 4]
    b = [2, 4, 5]
    assert perf.common_elements(a, b) == [2, 4]
    print("common ok")


if __name__ == "__main__":
    test_common()
    test_fib()
    test_count_pairs()
    test_dedupe()
    print("ALL OK")
