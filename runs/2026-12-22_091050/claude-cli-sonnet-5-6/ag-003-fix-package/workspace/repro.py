from textstats import summarize

cases = [
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("a\tbb\n\n  ccc  ", {"words": 3, "unique": 3, "avg_len": 2.0}),
    ("hi ... !", {"words": 1, "unique": 1, "avg_len": 2.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("  ?! ", {"words": 0, "unique": 0, "avg_len": 0.0}),
]
failed = 0
for text, want in cases:
    try:
        got = summarize(text)
    except Exception as e:
        got = repr(e)
    ok = got == want
    failed += not ok
    print("PASS" if ok else "FAIL", repr(text), got)
raise SystemExit(1 if failed else 0)
