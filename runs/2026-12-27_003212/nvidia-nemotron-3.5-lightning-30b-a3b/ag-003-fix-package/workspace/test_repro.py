import sys
sys.path.insert(0, '.')
from textstats.core import summarize

# Test 1: Basic functionality
print("Test 1 - Basic:")
print(summarize("Hello world"))

# Test 2: Case insensitivity
print("\nTest 2 - Case insensitivity:")
print(summarize("Dog. dog"))

# Test 3: Punctuation stripping
print("\nTest 3 - Punctuation stripping:")
print(summarize("Hello, world!"))

# Test 4: Whitespace (tabs/newlines/multiple spaces)
print("\nTest 4 - Whitespace:")
print(summarize("Hello\tworld\nfoo  bar"))

# Test 5: Empty input
print("\nTest 5 - Empty:")
print(summarize(""))

# Test 6: Only punctuation
print("\nTest 6 - Only punctuation:")
print(summarize("... !!! ..."))

# Test 7: Mixed case with punctuation
print("\nTest 7 - Mixed case punctuation:")
print(summarize("The THE the."))