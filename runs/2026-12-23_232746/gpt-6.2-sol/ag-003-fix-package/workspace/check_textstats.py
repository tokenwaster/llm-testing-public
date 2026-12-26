from textstats import summarize


cases = [
    ("red\tblue\ngreen  gold\u00a0black", {"words": 5, "unique": 5, "avg_len": 4.2}),
    ("Dog. dog (DOG) !!!", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("Straße STRASSE", {"words": 2, "unique": 1, "avg_len": 6.5}),
    ("a bb d'd!", {"words": 3, "unique": 3, "avg_len": 2.0}),
    ("a b cccc dddd! eeeee", {"words": 5, "unique": 5, "avg_len": 3.0}),
    ("a b cccc", {"words": 3, "unique": 3, "avg_len": 2.0}),
    ("a bb ccccc", {"words": 3, "unique": 3, "avg_len": 2.67}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    (" \t\n ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... !? ()", {"words": 0, "unique": 0, "avg_len": 0.0}),
]

failures = 0
for text, expected in cases:
    try:
        actual = summarize(text)
        assert actual == expected and type(actual["avg_len"]) is float, actual
    except Exception as exc:
        failures += 1
        print(f"FAIL {text!r}: expected {expected}; got {type(exc).__name__}: {exc}")

print(f"{len(cases) - failures}/{len(cases)} checks passed")
raise SystemExit(bool(failures))
