from textstats import summarize

CASES = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    (" \t\n ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... !? ()", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("a\tbb\nccc   dddd", {"words": 4, "unique": 4, "avg_len": 2.5}),
    ("Hello , (hello) \"World\"!", {"words": 3, "unique": 2, "avg_len": 5.0}),
    ("a bb bb", {"words": 3, "unique": 2, "avg_len": 1.67}),
    ("don't stop", {"words": 2, "unique": 2, "avg_len": 4.5}),
]

failed = 0
for text, want in CASES:
    try:
        got = summarize(text)
    except Exception as e:
        got = repr(e)
    ok = got == want
    failed += not ok
    print("ok  " if ok else "FAIL", repr(text), got, "" if ok else f"want {want}")
print("failed:", failed)
raise SystemExit(bool(failed))
