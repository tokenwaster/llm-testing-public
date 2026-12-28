import sys
sys.path.insert(0, '.')
from collkit import chunk, flatten, group_by, take_while, unique, partition, windows

# test_chunk
assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
assert chunk([], 3) == []
try:
    chunk([1], 0)
    assert False, "should raise ValueError"
except ValueError:
    pass

# test_flatten
assert flatten([1, [2, 3], [4], 5]) == [1, 2, 3, 4, 5]
assert flatten(["ab", ["c"]]) == ["ab", "c"]

# test_group_by
g = group_by([1, 2, 3, 4], lambda x: x % 2)
assert g == {1: [1, 3], 0: [2, 4]}

# test_take_while
t = take_while([2, 4, 5, 6], lambda x: x % 2 == 0)
assert t == [2, 4]
t = take_while([1, 2], lambda x: x > 5)
assert t == []

# test_unique_values
u = unique([3, 1, 3, 2, 1])
assert sorted(u) == [1, 2, 3]

# test_partition_union
y, n = partition([1, 2, 3, 4], lambda x: x > 2)
assert sorted(y + n) == [1, 2, 3, 4]
assert y == [3, 4] and n == [1, 2]

# test_windows_first
w = windows([1, 2, 3, 4], 2)
assert w[0] == [1, 2]

# test_unique_order
u2 = unique([3, 1, 3, 2, 1])
assert u2 == [3, 1, 2]

# test_partition_orientation
y, n = partition([1, 2, 3, 4], lambda x: x > 2)
assert y == [3, 4] and n == [1, 2]

# test_windows_complete
w2 = windows([1, 2, 3, 4], 2)
assert w2 == [[1, 2], [2, 3], [3, 4]]

print("All tests passed")
