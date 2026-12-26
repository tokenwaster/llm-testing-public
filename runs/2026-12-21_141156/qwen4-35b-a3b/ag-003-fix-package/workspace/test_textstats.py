from textstats import summarize

# Basic mixed whitespace
r = summarize("Hello   world\there\n  foo")
assert r == {"words": 4, "unique": 4, "avg_len": 4.25}, r

# Case-insensitive uniqueness + punctuation stripping
r = summarize('Dog. dog "Dog" (dog)')
assert r == {"words": 4, "unique": 1, "avg_len": 3.0}, r

# Punctuation-only tokens ignored
r = summarize("hi ..., !!! ?;")
assert r == {"words": 1, "unique": 1, "avg_len": 2.0}, r

# Empty / no words
assert summarize("") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize("   \n\t ") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize("...!!!") == {"words": 0, "unique": 0, "avg_len": 0.0}

# Rounding to 2 decimals
r = summarize("a bb ccc dddd")
assert r == {"words": 4, "unique": 4, "avg_len": 2.5}, r

print("All tests passed.")
