from textstats import summarize

# Extra edge cases
extra = [
    # only whitespace
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    # punctuation-only tokens mixed with words
    ("hello ... world !!!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    # punctuation on both sides, case-insensitive uniqueness
    ("'Dog.' (DOG) dog!", {"words": 3, "unique": 1, "avg_len": 3.0}),
    # internal punctuation preserved, only leading/trailing stripped
    ("don't stop", {"words": 2, "unique": 2, "avg_len": 4.5}),
    # rounding to 2 decimals
    ("a ab abc", {"words": 3, "unique": 3, "avg_len": 2.0}),
    ("aa bb c", {"words": 3, "unique": 3, "avg_len": 1.67}),
    # non-string-ish safety: unicode words
    ("café naïve", {"words": 2, "unique": 2, "avg_len": 5.0}),
    # token that becomes empty after strip of mixed punct
    ("( ) ' . ,", {"words": 0, "unique": 0, "avg_len": 0.0}),
]

ok = True
for text, expected in extra:
    result = summarize(text)
    match = result == expected
    ok = ok and match
    print(("OK  " if match else "FAIL"), repr(text), "->", result, "expected", expected)

# avg_len must be a float even when exact
r = summarize("hello")
assert isinstance(r["avg_len"], float), r
assert r == {"words": 1, "unique": 1, "avg_len": 5.0}, r
print("float type check OK:", r)
print("ALL EXTRA PASS" if ok else "SOME EXTRA FAILED")
