from textstats import summarize

cases = [
    ("basic", "Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("case and punct", 'Dog. dog DOG! "dog," (Dog)', {"words": 5, "unique": 1, "avg_len": 3.0}),
    ("whitespace", "one\ttwo\nthree   four\r\nfive", {"words": 5, "unique": 5, "avg_len": 3.8}),
    ("punct only tokens", "hello ... , !? world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("empty", "", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("whitespace only", "   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("only punct", ".,;:!?\"'()  ...  !!!", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("rounding", "a bb cccc", {"words": 3, "unique": 3, "avg_len": 2.33}),
    ("internal punct", "don't stop; won't stop.", {"words": 4, "unique": 3, "avg_len": 4.5}),
    ("leading trailing space", "  hello  world  ", {"words": 2, "unique": 2, "avg_len": 5.0}),
]

failed = 0
for name, text, expected in cases:
    try:
        actual = summarize(text)
    except Exception as exc:
        print(f"ERROR [{name}]: raised {type(exc).__name__}: {exc}")
        failed += 1
        continue
    if actual != expected:
        print(f"FAIL  [{name}]: got {actual}, expected {expected}")
        failed += 1
    else:
        print(f"PASS  [{name}]: {actual}")

print(f"\n{len(cases) - failed}/{len(cases)} passed, {failed} failed")
if failed:
    raise SystemExit(1)
