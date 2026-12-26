from textstats import summarize

# Test 1: Basic functionality
result = summarize("Hello world hello")
print(f"Test 1: {result}")
assert result == {"words": 3, "unique": 2, "avg_len": 5.0}, f"FAIL: {result}"

# Test 2: Multiple whitespace
result = summarize("Hello    world\t\nhello")
print(f"Test 2: {result}")
assert result == {"words": 3, "unique": 2, "avg_len": 5.0}, f"FAIL: {result}"

# Test 3: Case-insensitive unique
result = summarize("Dog dog DOG")
print(f"Test 3: {result}")
assert result == {"words": 3, "unique": 1, "avg_len": 3.0}, f"FAIL: {result}"

# Test 4: Punctuation stripping
result = summarize("Dog. dog, DOG!")
print(f"Test 4: {result}")
assert result == {"words": 3, "unique": 1, "avg_len": 3.0}, f"FAIL: {result}"

# Test 5: Only punctuation tokens
result = summarize("... , ; ! ?")
print(f"Test 5: {result}")
assert result == {"words": 0, "unique": 0, "avg_len": 0.0}, f"FAIL: {result}"

# Test 6: Empty input
result = summarize("")
print(f"Test 6: {result}")
assert result == {"words": 0, "unique": 0, "avg_len": 0.0}, f"FAIL: {result}"

# Test 7: Mixed punctuation and words
result = summarize("Hello, world! How are you?")
print(f"Test 7: {result}")
assert result == {"words": 5, "unique": 5, "avg_len": 3.8}, f"FAIL: {result}"

# Test 8: Word with leading/trailing punctuation
result = summarize("'Hello'")
print(f"Test 8: {result}")
assert result == {"words": 1, "unique": 1, "avg_len": 5.0}, f"FAIL: {result}"

# Test 9: avg_len rounding
result = summarize("abc de")
print(f"Test 9: {result}")
assert result == {"words": 2, "unique": 2, "avg_len": 3.5}, f"FAIL: {result}"

print("\nAll tests passed!")
