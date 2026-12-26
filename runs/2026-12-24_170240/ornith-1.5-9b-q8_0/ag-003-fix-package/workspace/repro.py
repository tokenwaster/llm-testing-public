from textstats import summarize

# Spec spot-checks
assert summarize("") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize("   ") == {"words": 0, "unique": 0, "avg_len": 0.0}
assert summarize("...") == {"words": 0, "unique": 0, "avg_len": 0.0}
# "Dog." and "dog" are the same word (case-insensitive, trailing punctuation stripped)
assert summarize("Dog. and dog.") == {"words": 3, "unique": 2, "avg_len": 3.0}
# only-punctuation token doesn't count as a word
assert summarize("a ( ) , b") == {"words": 2, "unique": 2, "avg_len": 1.0}
# whitespace variants
assert summarize("a\tb\nc") == {"words": 3, "unique": 3, "avg_len": 1.0}
# avg_len rounded to 2 decimals
assert summarize("abc de") == {"words": 2, "unique": 2, "avg_len": 2.5}
print("All spec checks passed.")
