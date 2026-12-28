from textstats import summarize

# Test 1: basic
print("Test 1:", summarize("Hello world"))

# Test 2: multiple whitespace
print("Test 2:", summarize("Hello   world\tfoo\nbar"))

# Test 3: case-insensitive + punctuation
print("Test 3:", summarize("Dog. dog! dog"))

# Test 4: token only punctuation should not count
print("Test 4:", summarize("Hello !!! world"))

# Test 5: empty
print("Test 5:", summarize(""))

# Test 6: no words
print("Test 6:", summarize("!!! ??? ..."))