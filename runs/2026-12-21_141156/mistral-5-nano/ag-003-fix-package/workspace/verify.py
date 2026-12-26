from textstats import summarize

cases = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("hello\tworld\nfoo  bar", {"words": 4, "unique": 4, "avg_len": 4.0}),
    ("... !!! ???", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Hello, world!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("(test) \"quoted\"", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("a", {"words": 1, "unique": 1, "avg_len": 1.0}),
    ("One two THREE", {"words": 3, "unique": 3, "avg_len": 3.67}),
    ("... --- !!!", {"words": 1, "unique": 1, "avg_len": 3.0}),
    ("Cat, cat! CAT?", {"words": 3, "unique": 1, "avg_len": 3.0}),
    # no(2) + words(5) + here(4) = 11/3 = 3.67
    ("no  words\there", {"words": 3, "unique": 3, "avg_len": 3.67}),
]

ok = True
for text, expected in cases:
    got = summarize(text)
    status = "PASS" if got == expected else "FAIL"
    if got != expected:
        ok = False
    print(f"{status}: {text!r} -> {got} (expected {expected})")

r = summarize("hi")
assert isinstance(r["avg_len"], float), type(r["avg_len"])
assert isinstance(r["words"], int) and isinstance(r["unique"], int)
assert set(r) == {"words", "unique", "avg_len"}

print("ALL PASS" if ok else "SOME FAILED")
