from textstats import summarize

cases = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... !!!", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Dog. dog\tCAT\n  cat", {"words": 4, "unique": 2, "avg_len": 3.0}),
    ("Hello, world!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("a\tb\nc   d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("(Hello) \"world\"", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("The quick brown fox.", {"words": 4, "unique": 4, "avg_len": 4.0}),
]

fails = 0
for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:
        got = f"RAISED {type(e).__name__}: {e}"
    ok = got == expected
    if not ok:
        fails += 1
    print(("PASS" if ok else "FAIL"), repr(text), "->", got, "" if ok else f"(expected {expected})")
print("failures:", fails)
