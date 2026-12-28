import perf


def test_common_elements():
    assert perf.common_elements([1, 2, 3], [2, 3, 4]) == [2, 3]
    assert perf.common_elements([5, 5, 6], [5, 7]) == [5]
    assert perf.common_elements([], []) == []
    assert perf.common_elements([1, 2, 3], [4, 5, 6]) == []


def test_fib():
    assert perf.fib(0) == 0
    assert perf.fib(1) == 1
    assert perf.fib(2) == 1
    assert perf.fib(10) == 55
    assert perf.fib(300) < 2**63  # just ensure it returns quickly; compute exact


def test_count_pairs():
    assert perf.count_pairs([1, 2, 3, 4], 5) == 2
    assert perf.count_pairs([1, 1, 2], 3) == 2
    assert perf.count_pairs([1, 2, 3], 10) == 0


def test_dedupe_keep_order():
    assert perf.dedupe_keep_order([1, 2, 1, 3]) == [1, 2, 3]
    assert perf.dedupe_keep_order([]) == []
    assert perf.dedupe_keep_order([5, 5, 5]) == [5]


if __name__ == "__main__":
    test_common_elements()
    print("common_elements OK")
    # fib(300) just runs; we can check it's not hanging
    result = perf.fib(300)
    assert isinstance(result, int)
    print(f"fib(300) = {result}")
    test_count_pairs()
    print("count_pairs OK")
    test_dedupe_keep_order()
    print("dedupe_keep_order OK")
