from textstats import summarize

cases = [
    ("Hello, world! How are you?", {"words": 5, "unique": 5, "avg_len": 3.8}),
    ("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("!!! ??? ...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("a b c d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("one two three", {"words": 3, "unique": 3, "avg_len": 3.67}),
    # tokens: multiple, spaces, and, tabs, newlines -> 5 words, len sum 29 -> 5.8
    ("  multiple   spaces\tand\ttabs\nnewlines  ", {"words": 5, "unique": 5, "avg_len": 5.8}),
    # tokens: It's, a, test, (really), ok? -> cleaned: It's, a, test, really, ok -> 5 words, sum 17 -> 3.4
    ("It's a test (really) ok?", {"words": 5, "unique": 5, "avg_len": 3.4}),
    ("... ... ...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Hello, hello; HELLO!", {"words": 3, "unique": 1, "avg_len": 5.0}),
]

ok = True
for text, expected in cases:
    got = summarize(text)
    status = "OK " if got == expected else "FAIL"
    if got != expected:
        ok = False
    print(status, repr(text), "->", got, "expected", expected)

r = summarize("x")
assert set(r) == {"words", "unique", "avg_len"}, r
assert isinstance(r["avg_len"], float)
assert summarize("a bb ccc dddd")["avg_len"] == round((1 + 2 + 3 + 4) / 4, 2)
print("ALL OK" if ok else "FAILURES PRESENT")
