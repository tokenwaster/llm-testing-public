from textstats import summarize

cases = [
    ("Dog. dog cat", {"words": 3, "unique": 2, "avg_len": 3.0}),
    ("a\tb\nc   d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("hello, (world)! ...", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... !!! ,", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ('"Hi!" hi?', {"words": 2, "unique": 1, "avg_len": 2.0}),
]

failures = 0
for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:
        print(f"FAIL {text!r}: raised {type(e).__name__}: {e}")
        failures += 1
        continue
    ok = got == expected and isinstance(got["avg_len"], float)
    print(("PASS" if ok else "FAIL"), repr(text), "->", got, "expected", expected)
    if not ok:
        failures += 1

print(f"\n{failures} failure(s)")
