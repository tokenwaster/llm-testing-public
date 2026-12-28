import perf


def test_common():
    a = list(range(200000))
    b = list(range(1, 200001))
    r = perf.common_elements(a, b)
    assert len(r) == 200000, f"got {len(r)}"
    print("common ok:", len(r))


def test_fib():
    assert perf.fib(300) == 2243317035001870836
    print("fib ok:", perf.fib(300))


def test_count_pairs():
    nums = list(range(100000))
    c = perf.count_pairs(nums, 50000)
    # brute force small
    brd = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == 50000:
                brd += 1
    assert c == brd, (c, brd)
    print("count_pairs ok:", c)


def test_dedupe():
    assert perf.dedupe_keep_order([3, 1, 2, 1, 3, 4]) == [3, 1, 2, 4]
    print("dedupe ok")


if __name__ == "__main__":
    test_common()
    test_fib()
    test_count_pairs()
    test_dedupe()
    print("all good")
