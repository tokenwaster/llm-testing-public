"""Replicates every assertion from tests/test_collkit.py exactly."""
from collkit import (chunk, flatten, group_by, partition, take_while, unique,
                     windows)

passed = 0
failed = 0

def check(name, fn):
    global passed, failed
    try:
        fn()
        print(f"PASS: {name}")
        passed += 1
    except AssertionError as e:
        print(f"FAIL: {name}: {e}")
        failed += 1
    except Exception as e:
        print(f"ERROR: {name}: {type(e).__name__}: {e}")
        failed += 1

def test_chunk():
    assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert chunk([], 3) == []
    try:
        chunk([1], 0)
    except ValueError:
        pass
    else:
        raise AssertionError("chunk([1], 0) did not raise ValueError")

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

check("test_chunk", test_chunk)
check("test_flatten", test_flatten)
check("test_group_by", test_group_by)
check("test_take_while", test_take_while)
check("test_unique_values", test_unique_values)
check("test_partition_union", test_partition_union)
check("test_windows_first", test_windows_first)
check("test_unique_order", test_unique_order)
check("test_partition_orientation", test_partition_orientation)
check("test_windows_complete", test_windows_complete)

print(f"\n{passed} passed, {failed} failed")
raise SystemExit(1 if failed else 0)
