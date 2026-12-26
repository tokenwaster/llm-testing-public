import time

from perf import common_elements, count_pairs, dedupe_keep_order, fib


def check_correctness():
    assert common_elements([3, 1, 2, 3, 4], [2, 3, 5]) == [2, 3]
    assert common_elements([], [1, 2]) == []
    assert common_elements([1, 1, 1], [1]) == [1]
    assert common_elements([5, 4, 3], [6, 7]) == []

    expected_fibs = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]
    for n, expected in enumerate(expected_fibs):
        assert fib(n) == expected, (n, fib(n), expected)
    assert fib(-3) == -3

    assert count_pairs([1, 2, 3, 4], 5) == 2
    assert count_pairs([1, 1, 2, 3], 4) == 2
    assert count_pairs([2, 2, 2], 4) == 3
    assert count_pairs([], 4) == 0
    assert count_pairs([1], 2) == 0
    assert count_pairs([1, 2, 3], 100) == 0

    assert dedupe_keep_order([1, 2, 1, 3, 2]) == [1, 2, 3]
    assert dedupe_keep_order([]) == []
    assert dedupe_keep_order([4, 4, 4]) == [4]
    assert dedupe_keep_order(['a', 'b', 'a', 'c']) == ['a', 'b', 'c']


def check_timing():
    a = list(range(200_000))
    b = list(range(100_000, 300_000))
    start = time.perf_counter()
    result = common_elements(a, b)
    elapsed = time.perf_counter() - start
    assert result == list(range(100_000, 200_000))
    print(f"common_elements: {elapsed:.6f}s")
    assert elapsed < 2

    start = time.perf_counter()
    value = fib(300)
    elapsed = time.perf_counter() - start
    assert value == 222232244629420445529739893461909967206666939096499764990979600
    print(f"fib(300): {elapsed:.6f}s")
    assert elapsed < 2

    nums = list(range(100_000))
    start = time.perf_counter()
    result = count_pairs(nums, 99_999)
    elapsed = time.perf_counter() - start
    assert result == 50_000
    print(f"count_pairs: {elapsed:.6f}s")
    assert elapsed < 2

    items = [i % 1000 for i in range(200_000)]
    start = time.perf_counter()
    result = dedupe_keep_order(items)
    elapsed = time.perf_counter() - start
    assert result == list(range(1000))
    print(f"dedupe_keep_order: {elapsed:.6f}s")
    assert elapsed < 2


if __name__ == "__main__":
    check_correctness()
    print("correctness checks passed")
    check_timing()
    print("timing checks passed")
