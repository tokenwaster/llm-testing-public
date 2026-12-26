import sys
sys.path.insert(0, 'textstats')
from textstats.core import summarize

# Test 1: basic words separated by spaces
print(summarize("Hello world"))

# Test 2: multiple whitespace
print(summarize("  Hello   world  "))

# Test 3: punctuation stripping and case-insensitive unique
print(summarize("Dog. dog, DOG!"))

# Test 4: only punctuation
print(summarize(".,;:!?\"'()"))
