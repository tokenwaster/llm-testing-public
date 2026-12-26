from collkit import chunk, flatten, group_by, partition, take_while, unique, windows

# test_chunk
assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
assert chunk([], 3) == []
try:
    chunk([1], 0)
    raise AssertionError("should raise")
except ValueError:
    pass
print("test_chunk PASS")

# test_flatten
assert flatten([1, [2, 3], [4], 5]) == [1, 2, 3, 4, 5]
assert flatten(["ab", ["c"]]) == ["ab", "c"]
print("test_flatten PASS")

# test_group_by
assert group_by([1, 2, 3, 4], lambda x: x % 2) == {1: [1, 3], 0: [2, 4]}
print("test_group_by PASS")

# test_take_while
assert take_while([2, 4, 5, 6], lambda x: x % 2 == 0) == [2, 4]
assert take_while([1, 2], lambda x: x > 5) == []
print("test_take_while PASS")

# test_unique_values
assert sorted(unique([3, 1, 3, 2, 1])) == [1, 2, 3]
print("test_unique_values PASS")

# test_partition_union
y, n = partition([1, 2, 3, 4], lambda x: x > 2)
assert sorted(y + n) == [1, 2, 3, 4]
print("test_partition_union PASS")

# test_windows_first
assert windows([1, 2, 3, 4], 2)[0] == [1, 2]
print("test_windows_first PASS")

# test_unique_order
assert unique([3, 1, 3, 2, 1]) == [3, 1, 2]
print("test_unique_order PASS")

# test_partition_orientation
y, n = partition([1, 2, 3, 4], lambda x: x > 2)
assert y == [3, 4] and n == [1, 2]
print("test_partition_orientation PASS")

# test_windows_complete
assert windows([1, 2, 3, 4], 2) == [[1, 2], [2, 3], [3, 4]]
print("test_windows_complete PASS")

print("ALL 10 PASS")
