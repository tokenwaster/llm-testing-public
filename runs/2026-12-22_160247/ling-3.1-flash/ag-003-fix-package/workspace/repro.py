from textstats import summarize

cases = [
    ("Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("a\tb\nc  d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("... !!! ???", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Hello, world!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("(test) 'quoted'", {"words": 2, "unique": 2, "avg_len": 6.0}),
]

for text, expected in cases:
    try:
        result = summarize(text)
    except Exception as e:
        result = f"RAISED {type(e).__name__}: {e}"
    status = "OK " if result == expected else "FAIL"
    print(f"{status} input={text!r:30} expected={expected} got={result}")
