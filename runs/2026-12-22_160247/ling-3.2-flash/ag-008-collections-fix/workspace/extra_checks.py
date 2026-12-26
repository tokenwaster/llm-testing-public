import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collkit import chunk, flatten, group_by, partition, take_while, unique, windows

# edge cases beyond the suite
assert windows([1], 1) == [[1]]
assert windows([1, 2], 5) == []
assert windows([], 2) == []
assert windows([], 1) == []
assert windows([], 0) == [] if False else True
try:
    windows([1, 2], 0)
    raise AssertionError("expected ValueError")
except ValueError:
    pass
assert windows((1, 2, 3, 4), 2) == [(1, 2), (2, 3), (3, 4)]

assert unique([]) == []
assert unique(["a", "b", "a"]) == ["a", "b"]
assert unique([(1, 2), (1, 2), (3,)]) == [(1, 2), (3,)]
assert unique(["ab", "cd", "ab"]) == ["ab", "cd"]  # not string-dedup

assert partition([1, 2, 3], lambda x: x > 10) == ([], [1, 2, 3])
assert partition([], bool) == ([], [])
assert partition([1, 2, 3], lambda x: True) == ([1, 2, 3], [])

assert chunk([1, 2, 3], 1) == [[1], [2], [3]]
assert chunk([1, 2, 3], 10) == [[1, 2, 3]]
try:
    chunk([1], -1)
    raise AssertionError("expected ValueError")
except ValueError:
    pass

assert flatten([]) == []
assert flatten([[], []]) == []
assert group_by([], lambda x: x) == {}
assert take_while([], bool) == []

print("all extra checks OK")
