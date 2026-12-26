from textstats import summarize

CASES = [
    ("", (0, 0, 0.0)),
    (" \t\n ", (0, 0, 0.0)),
    ("... !? ()", (0, 0, 0.0)),
    ("Dog. dog", (2, 1, 3.0)),
    ("a\tbb\nccc   dddd\r\n", (4, 4, 2.5)),
    ("(Hello), 'hello' -- \"World!\"", (4, 3, 4.25)),
    ("don't Don't", (2, 1, 5.0)),
    ("a bb bb", (3, 2, 1.67)),
]
failed = 0
for text, (w, u, a) in CASES:
    want = {"words": w, "unique": u, "avg_len": a}
    try:
        got = summarize(text)
        ok = got == want and isinstance(got["avg_len"], float)
    except Exception as e:
        got, ok = repr(e), False
    failed += not ok
    print("ok  " if ok else "FAIL", repr(text), got)
print("failed:", failed)
raise SystemExit(bool(failed))
