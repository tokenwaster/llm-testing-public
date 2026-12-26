from textstats import summarize

cases = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("!!! ...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("hello\tworld\nhello  world", {"words": 4, "unique": 2, "avg_len": 5.0}),
    ("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("Hello, world! \"Hello\" (world)", {"words": 4, "unique": 2, "avg_len": 5.0}),
    ("a bb ccc", {"words": 3, "unique": 3, "avg_len": 2.0}),
    ("...hello... world!!!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("  one   two\tthree\n", {"words": 3, "unique": 3, "avg_len": 3.67}),  # (3+3+5)/3=3.666...
]

for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:
        print(f"FAIL {text!r}: raised {type(e).__name__}: {e}  (expected {expected})")
        continue
    status = "OK  " if got == expected else "FAIL"
    print(f"{status} {text!r}: got {got} expected {expected}")
