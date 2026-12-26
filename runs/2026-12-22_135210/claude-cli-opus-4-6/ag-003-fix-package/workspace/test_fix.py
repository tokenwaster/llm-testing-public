from textstats import summarize

# Empty input
assert summarize("") == {"words": 0, "unique": 0, "avg_len": 0.0}

# Only punctuation
assert summarize("... !!! ???") == {"words": 0, "unique": 0, "avg_len": 0.0}

# Basic
assert summarize("hello world") == {"words": 2, "unique": 2, "avg_len": 5.0}

# Case insensitive + punctuation stripping
result = summarize("Dog. dog cat")
assert result == {"words": 3, "unique": 2, "avg_len": 3.0}, result

# Tabs and newlines
result = summarize("one\ttwo\nthree")
assert result == {"words": 3, "unique": 3, "avg_len": 3.67}, result

# Multiple spaces
result = summarize("a   b")
assert result == {"words": 2, "unique": 2, "avg_len": 1.0}, result

print("All tests passed.")
