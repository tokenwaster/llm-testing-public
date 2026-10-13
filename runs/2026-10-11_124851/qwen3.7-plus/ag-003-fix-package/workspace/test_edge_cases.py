from textstats import summarize

# Test 1: Empty input should not raise
try:
    result = summarize("")
    print(f"Test 1 (empty): {result}")
    assert result == {"words": 0, "unique": 0, "avg_len": 0.0}, f"FAIL: {result}"
    print("  PASS")
except Exception as e:
    print(f"  FAIL: raised {type(e).__name__}: {e}")

# Test 2: Multiple whitespace types
result = summarize("hello\tworld\nfoo  bar")
print(f"Test 2 (multi-whitespace): {result}")
assert result["words"] == 4, f"FAIL: words={result['words']}, expected 4"
print("  PASS")

# Test 3: Case-insensitive unique
result = summarize("Dog dog DOG")
print(f"Test 3 (case-insensitive): {result}")
assert result["unique"] == 1, f"FAIL: unique={result['unique']}, expected 1"
print("  PASS")

# Test 4: Punctuation-only tokens should not count
result = summarize("Hello , world .")
print(f"Test 4 (punctuation-only): {result}")
assert result["words"] == 2, f"FAIL: words={result['words']}, expected 2"
print("  PASS")

# Test 5: Punctuation stripped for avg_len
result = summarize("Dog.")
print(f"Test 5 (punctuation stripped): {result}")
assert result["words"] == 1
assert result["unique"] == 1
assert result["avg_len"] == 3.0, f"FAIL: avg_len={result['avg_len']}, expected 3.0"
print("  PASS")

# Test 6: Case-insensitive with punctuation
result = summarize("Dog. dog")
print(f"Test 6 (case+punct): {result}")
assert result["unique"] == 1, f"FAIL: unique={result['unique']}, expected 1"
print("  PASS")

# Test 7: Only punctuation
result = summarize("... !!! ???")
print(f"Test 7 (only punctuation): {result}")
assert result == {"words": 0, "unique": 0, "avg_len": 0.0}, f"FAIL: {result}"
print("  PASS")

# Test 8: Mixed whitespace
result = summarize("  \t\n  hello \t\n world  ")
print(f"Test 8 (mixed whitespace): {result}")
assert result["words"] == 2, f"FAIL: words={result['words']}, expected 2"
print("  PASS")

# Test 9: Punctuation in middle of word (should not be stripped)
result = summarize("it's don't")
print(f"Test 9 (punctuation in middle): {result}")
assert result["words"] == 2, f"FAIL: words={result['words']}, expected 2"
# "it's" has length 4, "don't" has length 5, avg = 4.5
assert result["avg_len"] == 4.5, f"FAIL: avg_len={result['avg_len']}, expected 4.5"
print("  PASS")

# Test 10: Multiple punctuation at end
result = summarize("Hello!!! World...")
print(f"Test 10 (multiple punctuation): {result}")
assert result["words"] == 2, f"FAIL: words={result['words']}, expected 2"
assert result["avg_len"] == 5.0, f"FAIL: avg_len={result['avg_len']}, expected 5.0"
print("  PASS")

print("\nAll tests passed!")
