from textstats import summarize

cases = [
    # (input, expected)
    ("Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("a\tb\nc  d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("... !!! ???", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Hello, world!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("(test) 'quoted'", {"words": 2, "unique": 2, "avg_len": 5.0}),  # (4+6)/2
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("hello ... world !!!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("'Dog.' (DOG) dog!", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("don't stop", {"words": 2, "unique": 2, "avg_len": 4.5}),  # internal apostrophe kept
    ("a ab abc", {"words": 3, "unique": 3, "avg_len": 2.0}),
    ("aa bb c", {"words": 3, "unique": 3, "avg_len": 1.67}),
    ("café naïve", {"words": 2, "unique": 2, "avg_len": 4.5}),  # (4+5)/2
    ("( ) ' . ,", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("one", {"words": 1, "unique": 1, "avg_len": 3.0}),  # len("one") == 3
    ("  spaced   out  ", {"words": 2, "unique": 2, "avg_len": 4.5}),  # (6+3)/2
    ("Cat; cat: CAT!", {"words": 3, "unique": 1, "avg_len": 3.0}),
]

all_ok = True
for text, expected in cases:
    result = summarize(text)
    match = result == expected
    all_ok = all_ok and match
    print(("OK  " if match else "FAIL"), repr(text), "->", result)

# avg_len must always be a float
r = summarize("hello")
assert isinstance(r["avg_len"], float) and r["avg_len"] == 5.0
r = summarize("")
assert isinstance(r["avg_len"], float) and r["avg_len"] == 0.0

print("\nALL PASS" if all_ok else "\nFAILURES PRESENT")
