import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "textstats"))

# Import the package first
import textstats

# Test 1: basic functionality
print("Test 1 - basic:")
print(textstats.summarize("Hello world"))

# Test 2: case-insensitive unique
print("\nTest 2 - case insensitive:")
print(textstats.summarize("Dog. dog"))

# Test 3: punctuation stripping
print("\nTest 3 - punctuation:")
print(textstats.summarize("Hello, world!"))

# Test 4: only punctuation
print("\nTest 4 - only punctuation:")
print(textstats.summarize("... !!"))

# Test 5: empty input
print("\nTest 5 - empty:")
print(textstats.summarize(""))

# Test 6: multiple whitespaces
print("\nTest 6 - multiple spaces:")
print(textstats.summarize("Hello   world"))

# Test 7: avg_len rounding
print("\nTest 7 - avg_len:")
print(textstats.summarize("a bb ccc"))