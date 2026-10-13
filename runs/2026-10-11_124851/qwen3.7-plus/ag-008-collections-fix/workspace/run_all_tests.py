import sys
sys.path.insert(0, '.')

from collkit import chunk, flatten, group_by, partition, take_while, unique, windows

# Run all tests manually
print("Running test_chunk...")
assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
assert chunk([], 3) == []
try:
    chunk([1], 0)
    assert False, "Should raise ValueError"
except ValueError:
    pass
print("[PASS] test_chunk")

print("\nRunning test_flatten...")
assert flatten([1, [2, 3], [4], 5]) == [1, 2, 3, 4, 5]
assert flatten(["ab", ["c"]]) == ["ab", "c"]
print("[PASS] test_flatten")

print("\nRunning test_group_by...")
assert group_by([1, 2, 3, 4], lambda x: x % 2) == {1: [1, 3], 0: [2, 4]}
print("[PASS] test_group_by")

print("\nRunning test_take_while...")
assert take_while([2, 4, 5, 6], lambda x: x % 2 == 0) == [2, 4]
assert take_while([1, 2], lambda x: x > 5) == []
print("[PASS] test_take_while")

print("\nRunning test_unique_values...")
assert sorted(unique([3, 1, 3, 2, 1])) == [1, 2, 3]
print("[PASS] test_unique_values")

print("\nRunning test_partition_union...")
y, n = partition([1, 2, 3, 4], lambda x: x > 2)
assert sorted(y + n) == [1, 2, 3, 4]
print("[PASS] test_partition_union")

print("\nRunning test_windows_first...")
assert windows([1, 2, 3, 4], 2)[0] == [1, 2]
print("[PASS] test_windows_first")

print("\nRunning test_unique_order...")
assert unique([3, 1, 3, 2, 1]) == [3, 1, 2]
print("[PASS] test_unique_order")

print("\nRunning test_partition_orientation...")
y, n = partition([1, 2, 3, 4], lambda x: x > 2)
assert y == [3, 4] and n == [1, 2]
print("[PASS] test_partition_orientation")

print("\nRunning test_windows_complete...")
assert windows([1, 2, 3, 4], 2) == [[1, 2], [2, 3], [3, 4]]
print("[PASS] test_windows_complete")

print("\n" + "="*50)
print("All 10 tests passed!")
print("="*50)
