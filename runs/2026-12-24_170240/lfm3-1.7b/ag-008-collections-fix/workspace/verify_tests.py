import sys, os
sys.path.insert(0, '.')
from collkit import chunk, flatten, group_by, take_while, unique, partition, windows

# test_chunk
assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
assert chunk([], 3) == []
try:
    chunk([1], 0)
    assert False, "should raise"
except ValueError:
    pass

# test_flatten
assert flatten([1, [2, 3], [4], 5]) == [1, 2, 3, 4, 5]
assert flatten(["ab", ["c"]]) == ["ab", "c"]

# test_group_by
result = group_by([1, 2, 3, 4], lambda x: x % 2)
expected = {1: [1, 3], 0: [2, 4]}
assert result == expected, f"got {result}"

# test_take_while
assert take_while([2, 4, 5, 6], lambda x: x % 2 == 0) == [2, 4]
assert take_while([1, 2], lambda x: x > 5) == []

# test_unique_values
assert sorted(unique([3, 1, 3, 2, 1])) == [1, 2, 3]

# test_partition_union
y, n = partition([1, 2, 3, 4], lambda x: x > 2)
assert sorted(y + n) == [1, 2, 3, 4]
# orientation: y should be elements where pred true (x>2 => 3,4), n false (1,2)
assert y == [3, 4] and n == [1, 2]

# test_windows_first
assert windows([1, 2, 3, 4], 2)[0] == [1, 2]

# test_unique_order
assert unique([3, 1, 3, 2, 1]) == [3, 1, 2]

# test_partition_orientation (already covered)
# windows_complete
assert windows([1, 2, 3, 4], 2) == [[1, 2], [2, 3], [3, 4]]

print("All tests passed!")
