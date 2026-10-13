import time
import perf


def ref_fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def ref_count_pairs(nums, target):
    c = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                c += 1
    return c


def test_correctness():
    # common_elements
    assert perf.common_elements([1, 2, 3, 4], [3, 4, 5, 6]) == [3, 4]
    assert perf.common_elements([], [1, 2]) == []
    assert perf.common_elements([1, 1, 2], [1, 2, 2]) == [1, 2]
    assert perf.common_elements([5], [5]) == [5]

    # fib
    for n in (0, 1, 2, 3, 10, 50, 300):
        assert perf.fib(n) == ref_fib(n), f"fib({n}) mismatch"

    # count_pairs
    assert perf.count_pairs([1, 1, 2, 3, 1, 2], 4) == 4
    assert perf.count_pairs([1, 2, 3, 4, 5], 5) == 2
    assert perf.count_pairs([], 5) == 0
    assert perf.count_pairs([1, 1, 1], 2) == 3

    # cross-check against reference on random data
    import random
    for _ in range(50):
        n = random.randint(0, 60)
        nums = [random.randint(-10, 10) for _ in range(n)]
        target = random.randint(-20, 20)
        assert perf.count_pairs(nums, target) == ref_count_pairs(nums, target)

    # dedupe_keep_order
    assert perf.dedupe_keep_order([3, 1, 3, 2, 1, 2]) == [3, 1, 2]
    assert perf.dedupe_keep_order([]) == []
    assert perf.dedupe_keep_order([1]) == [1]

    print("All correctness tests passed.")


def test_timing():
    import random

    a = list(range(200000))
    b = list(range(100000, 300000))
    t0 = time.time()
    perf.common_elements(a, b)
    print(f"common_elements (200k x 200k): {time.time() - t0:.4f}s")

    t0 = time.time()
    perf.fib(300)
    print(f"fib(300): {time.time() - t0:.6f}s")

    nums = [random.randint(-10**6, 10**6) for _ in range(100000)]
    t0 = time.time()
    perf.count_pairs(nums, 0)
    print(f"count_pairs (100k): {time.time() - t0:.4f}s")

    items = [random.randint(0, 1000) for _ in range(200000)]
    t0 = time.time()
    perf.dedupe_keep_order(items)
    print(f"dedupe_keep_order (200k): {time.time() - t0:.4f}s")


if __name__ == "__main__":
    test_correctness()
    test_timing()
