import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collkit import chunk, flatten, group_by, partition, take_while, unique, windows

# unique: order-preserving, handles unhashable-free inputs, empty
assert unique([]) == []
assert unique([3, 1, 3, 2, 1]) == [3, 1, 2]
assert unique(["a", "b", "a"]) == ["a", "b"]

# partition: matches first, non-matches second, empty input
assert partition([], lambda x: True) == ([], [])
assert partition([1, 2, 3, 4], lambda x: x > 2) == ([3, 4], [1, 2])
assert partition([1, 2, 3, 4], lambda x: False) == ([], [1, 2, 3, 4])

# windows: includes final window, k == len, k > len, k <= 0 raises
assert windows([1, 2, 3, 4], 2) == [[1, 2], [2, 3], [3, 4]]
assert windows([1, 2, 3, 4], 4) == [[1, 2, 3, 4]]
assert windows([1, 2, 3, 4], 5) == []
assert windows([], 3) == []
assert windows([1, 2, 3], 1) == [[1], [2], [3]]
for bad in (0, -1):
    try:
        windows([1, 2], bad)
    except ValueError:
        pass
    else:
        raise AssertionError("windows should raise for k=%r" % bad)

# untouched helpers still behave
assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
assert flatten([1, [2, 3], [4], 5]) == [1, 2, 3, 4, 5]
assert group_by([1, 2, 3, 4], lambda x: x % 2) == {1: [1, 3], 0: [2, 4]}
assert take_while([2, 4, 5, 6], lambda x: x % 2 == 0) == [2, 4]

print("all edge checks passed")
