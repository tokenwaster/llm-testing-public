import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collkit import unique, partition, windows

print(unique([3, 1, 3, 2, 1]))
print(partition([1, 2, 3, 4], lambda x: x > 2))
print(windows([1, 2, 3, 4], 2), windows([1, 2, 3], 3), windows([1], 5), windows([], 2))
print(unique(["b", "a", "b"]))
