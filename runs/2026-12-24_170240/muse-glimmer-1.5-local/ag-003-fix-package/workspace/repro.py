from textstats import summarize

cases = [
    ("Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("Dog. dog DOG!", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("a\tb\nc  d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... hello ...", {"words": 1, "unique": 1, "avg_len": 5.0}),
    ("Hello, HELLO! hello?", {"words": 3, "unique": 1, "avg_len": 5.0}),
    ("(Hi) 'there' \"you\"", {"words": 3, "unique": 3, "avg_len": 3.33}),
    ("The quick brown fox", {"words": 4, "unique": 4, "avg_len": 4.0}),
    ("one two three", {"words": 3, "unique": 3, "avg_len": 3.67}),
    ("... ??? !!!", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("don't stop", {"words": 2, "unique": 2, "avg_len": 4.5}),
]

failures = 0
for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:
        print(f"FAIL {text!r}: raised {type(e).__name__}: {e} (expected {expected})")
        failures += 1
        continue
    if got == expected:
        print(f"PASS {text!r}: {got}")
    else:
        print(f"FAIL {text!r}: got {got} expected {expected}")
        failures += 1

print("ALL PASS" if failures == 0 else f"{failures} FAILURES")
