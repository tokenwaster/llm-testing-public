from collkit import chunk, flatten, group_by, partition, take_while, unique, windows

def check(name, cond):
    print(f"{name}: {'PASS' if cond else 'FAIL'}")
    assert cond, name

check("test_chunk", chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]] and chunk([], 3) == [])
try:
    chunk([1], 0); check("test_chunk ValueError", False)
except ValueError:
    check("test_chunk ValueError", True)

check("test_flatten", flatten([1, [2, 3], [4], 5]) == [1, 2, 3, 4, 5] and flatten(["ab", ["c"]]) == ["ab", "c"])
check("test_group_by", group_by([1, 2, 3, 4], lambda x: x % 2) == {1: [1, 3], 0: [2, 4]})
check("test_take_while", take_while([2, 4, 5, 6], lambda x: x % 2 == 0) == [2, 4] and take_while([1, 2], lambda x: x > 5) == [])
check("test_unique_values", sorted(unique([3, 1, 3, 2, 1])) == [1, 2, 3])
y, n = partition([1, 2, 3, 4], lambda x: x > 2)
check("test_partition_union", sorted(y + n) == [1, 2, 3, 4])
check("test_windows_first", windows([1, 2, 3, 4], 2)[0] == [1, 2])
check("test_unique_order", unique([3, 1, 3, 2, 1]) == [3, 1, 2])
check("test_partition_orientation", y == [3, 4] and n == [1, 2])
check("test_windows_complete", windows([1, 2, 3, 4], 2) == [[1, 2], [2, 3], [3, 4]])
# edge cases
check("windows k>len", windows([1, 2], 3) == [])
check("windows k==len", windows([1, 2], 2) == [[1, 2]])
check("windows empty", windows([], 2) == [])
try:
    windows([1], 0); check("windows ValueError", False)
except ValueError:
    check("windows ValueError", True)
print("All checks passed")
