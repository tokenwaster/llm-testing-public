from collkit import chunk, flatten, group_by, partition, take_while, unique, windows

# Test unique order preservation
result = unique([3, 1, 3, 2, 1])
print(f"unique([3, 1, 3, 2, 1]) = {result}")
assert result == [3, 1, 2], f"Expected [3, 1, 2], got {result}"

# Test partition orientation
y, n = partition([1, 2, 3, 4], lambda x: x > 2)
print(f"partition([1, 2, 3, 4], x > 2) = y={y}, n={n}")
assert y == [3, 4] and n == [1, 2], f"Expected y=[3, 4], n=[1, 2], got y={y}, n={n}"

# Test windows complete
result = windows([1, 2, 3, 4], 2)
print(f"windows([1, 2, 3, 4], 2) = {result}")
assert result == [[1, 2], [2, 3], [3, 4]], f"Expected [[1, 2], [2, 3], [3, 4]], got {result}"

print("\nAll three bug fixes verified!")
