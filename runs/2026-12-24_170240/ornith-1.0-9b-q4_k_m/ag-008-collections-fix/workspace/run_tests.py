from collkit import (chunk, flatten, group_by, partition, take_while, unique, windows)

def test_chunk():
    assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert chunk([], 3) == []
    try:
        chunk([1], 0)
        assert False, "should raise"
    except ValueError:
        pass

def test_flatten():
    assert flatten([1, [2, 3], [4], 5]) == [1, 2, 3, 4, 5]
    assert flatten(["ab", ["c"]]) == ["ab", "c"]

def test_group_by():
    assert group_by([1, 2, 3, 4], lambda x: x % 2) == {1: [1, 3], 0: [2, 4]}

def test_take_while():
    assert take_while([2, 4, 5, 6], lambda x: x % 2 == 0) == [2, 4]
    assert take_while([1, 2], lambda x: x > 5) == []

def test_unique_values():
    assert sorted(unique([3, 1, 3, 2, 1])) == [1, 2, 3]

def test_partition_union():
    y, n = partition([1, 2, 3, 4], lambda x: x > 2)
    assert sorted(y + n) == [1, 2, 3, 4]

def test_windows_first():
    assert windows([1, 2, 3, 4], 2)[0] == [1, 2]

def test_unique_order():
    assert unique([3, 1, 3, 2, 1]) == [3, 1, 2]

def test_partition_orientation():
    y, n = partition([1, 2, 3, 4], lambda x: x > 2)
    assert y == [3, 4] and n == [1, 2]

def test_windows_complete():
    assert windows([1, 2, 3, 4], 2) == [[1, 2], [2, 3], [3, 4]]

tests = [test_chunk, test_flatten, test_group_by, test_take_while,
         test_unique_values, test_partition_union, test_windows_first,
         test_unique_order, test_partition_orientation, test_windows_complete]

passed = 0
failed = 0
for t in tests:
    try:
        t()
        print(f"PASS  {t.__name__}")
        passed += 1
    except Exception as e:
        print(f"FAIL  {t.__name__}: {e}")
        failed += 1

print(f"\n{passed}/{passed+failed} passed")
