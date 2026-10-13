from textstats import summarize

cases = [
    ("a\tb\nc  d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("... hi ! ok", {"words": 2, "unique": 2, "avg_len": 2.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \n\t ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("...", {"words": 0, "unique": 0, "avg_len": 0.0}),
]

for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:
        got = f"RAISED {type(e).__name__}: {e}"
    status = "OK  " if got == expected else "FAIL"
    print(status, repr(text), "->", got, "expected", expected)
