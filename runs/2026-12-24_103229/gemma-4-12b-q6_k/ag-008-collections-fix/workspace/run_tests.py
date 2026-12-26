import sys
import os
from collkit import (chunk, flatten, group_by, partition, take_while, unique,
                     windows)

# Manually import the test functions
import tests.test_collkit as test_module

def run_tests():
    test_functions = [
        "test_chunk", "test_flatten", "test_group_by",
        "test_take_while", "test_unique_values", "test_partition_union",
        "test_windows_first", "test_unique_order", "test_partition_orientation",
        "test_windows_complete"
    ]
    passed = 0
    failed = 0
    for func_name in test_functions:
        func = getattr(test_module, func_name)
        try:
            func()
            print(f"{func_name} passed")
            passed += 1
        except Exception as e:
            print(f"{func_name} failed: {e}")
            failed += 1
    print(f"\nPassed: {passed}, Failed: {failed}")

if __name__ == "__main__":
    run_tests()
