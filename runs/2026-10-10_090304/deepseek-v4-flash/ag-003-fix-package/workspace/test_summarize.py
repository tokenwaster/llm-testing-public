from textstats import summarize

cases = [
    ("Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("a\tb\nc  d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("!!! ??? ...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ('"Hello," she said!', {"words": 3, "unique": 3, "avg_len": 4.0}),
    ("a. b, c!", {"words": 3, "unique": 3, "avg_len": 1.0}),
    ("(abc) (ABC)", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("cat cats", {"words": 2, "unique": 2, "avg_len": 3.5}),
]

ok = True
for text, expected in cases:
    got = summarize(text)
    status = "OK " if got == expected else "FAIL"
    if got != expected:
        ok = False
    print(f"{status} {text!r}: got {got}, expected {expected}")

# avg_len rounding checks
assert summarize("a bb") == {"words": 2, "unique": 2, "avg_len": 1.5}
assert summarize("abcd a") == {"words": 2, "unique": 2, "avg_len": 2.5}
assert summarize("aaa aaa a") == {"words": 3, "unique": 2, "avg_len": 2.33}

print("\nAll assertions passed" if ok else "\nSome cases failed")