from textstats import summarize

tests = [
    ("hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("hello\tworld\nhello", {"words": 3, "unique": 2, "avg_len": 5.0}),
    ("hello   world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("Dog. dog \"DOG\",", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("Hello, !!! world?", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   !!! ... ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("a bb ccc", {"words": 3, "unique": 3, "avg_len": 2.0}),
    ("(hello) 'world':", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("a bb", {"words": 2, "unique": 2, "avg_len": 1.5}),
]

ok = True
for text, expected in tests:
    result = summarize(text)
    status = "OK " if result == expected else "FAIL"
    if status == "FAIL":
        ok = False
    print(f"{status} input={text!r} got={result} expected={expected}")

print("ALL PASS" if ok else "SOME FAILED")
