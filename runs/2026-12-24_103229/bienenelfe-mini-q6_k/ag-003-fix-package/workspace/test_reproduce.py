from textstats import summarize

tests = [
    ("A dog. dog B", {"words": 4, "unique": 3, "avg_len": 2.0}),
    ("Hello, world!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("one two three", {"words": 3, "unique": 3, "avg_len": 3.67}),
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("    \t\n\tdog\ndog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("garbage!!',?", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Punctuation: ...;", {"words": 0, "unique": 0, "avg_len": 0.0}),
]

for text, expected in tests:
    result = summarize(text)
    status = "OK" if result == expected else "FAIL"
    print(status, repr(text), "->", result, "expected", expected)
