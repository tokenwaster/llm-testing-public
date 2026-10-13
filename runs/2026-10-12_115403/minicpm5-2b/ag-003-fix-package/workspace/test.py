import sys
sys.path.insert(0, "textstats")
from textstats import summarize

# Test 1: multiple whitespace - tokenize uses split(" ")
print("Test 1:", summarize("Hello   world"))

# Test 2: case insensitive with trailing punctuation
print("Test 2:", summarize("Dog. dog; Dog"))

# Test 3: only punctuation -> should not count as a word
print("Test 3:", summarize("... --- !!?"))

# Test 4: empty input
print("Test 4:", summarize(""))

# Additional: mixed tokens, whitespace tabs newlines
print("Test 5:", summarize("foo\tbar\nbaz   qux"))
