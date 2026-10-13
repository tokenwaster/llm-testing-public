"""Manual verification of textstats.summarize against the specification."""

from textstats import summarize

fails = []


def check(text, expected):
    got = summarize(text)
    ok = got == expected
    print(("PASS " if ok else "FAIL "), repr(text), "->", got,
          "" if ok else f"(expected {expected})")
    if not ok:
        fails.append(text)


# empty / whitespace-only inputs must not raise
check("", {"words": 0, "unique": 0, "avg_len": 0.0})
check(" ", {"words": 0, "unique": 0, "avg_len": 0.0})
check("\t\n\r\f\v  \n", {"words": 0, "unique": 0, "avg_len": 0.0})

# punctuation-only tokens are not words
check("... !!! ???", {"words": 0, "unique": 0, "avg_len": 0.0})
check("hello ... world", {"words": 2, "unique": 2, "avg_len": 5.0})
check('"(\'", hi', {"words": 1, "unique": 1, "avg_len": 2.0})

# whitespace splitting of any kind
check("hello\tworld\nhello", {"words": 3, "unique": 2, "avg_len": 5.0})
check("a   b\t\tc\n\nd", {"words": 4, "unique": 4, "avg_len": 1.0})

# case-insensitive uniqueness with punctuation stripping
check("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0})
check('"Dog," dog! (DOG)', {"words": 3, "unique": 1, "avg_len": 3.0})
check("Cat, cat. CAT! cat?", {"words": 4, "unique": 1, "avg_len": 3.0})

# internal punctuation is preserved (only leading/trailing stripped)
check("don't don't", {"words": 2, "unique": 1, "avg_len": 5.0})
check("quick-brown", {"words": 1, "unique": 1, "avg_len": 11.0})

# avg_len rounding to 2 decimals
check("one two three", {"words": 3, "unique": 3, "avg_len": 3.67})
check("a bb ccc", {"words": 3, "unique": 3, "avg_len": 2.0})
check("ab", {"words": 1, "unique": 1, "avg_len": 2.0})
check("iiii jjj kk", {"words": 3, "unique": 3, "avg_len": 3.0})

# types
r = summarize("Hello world")
assert isinstance(r["words"], int) and isinstance(r["unique"], int), r
assert isinstance(r["avg_len"], float), r
r = summarize("")
assert isinstance(r["avg_len"], float), r

print()
print("FAILURES:", fails if fails else "none")
raise SystemExit(1 if fails else 0)
