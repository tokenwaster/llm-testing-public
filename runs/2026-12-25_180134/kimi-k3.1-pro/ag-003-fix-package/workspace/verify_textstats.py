from textstats import summarize

cases = {
    "": {"words": 0, "unique": 0, "avg_len": 0.0},
    " \t\n\r\v\f": {"words": 0, "unique": 0, "avg_len": 0.0},
    "... ,!? '()'": {"words": 0, "unique": 0, "avg_len": 0.0},
    "Dog. dog": {"words": 2, "unique": 1, "avg_len": 3.0},
    "one\ttwo\nthree   four": {"words": 4, "unique": 4, "avg_len": 3.75},
    "(Hello), HELLO! 'world'...": {"words": 3, "unique": 2, "avg_len": 5.0},
    "a bb cc": {"words": 3, "unique": 3, "avg_len": 1.67},
    "a\u00a0b\vc\fd": {"words": 4, "unique": 4, "avg_len": 1.0},
    "...cat ...dog! ...": {"words": 2, "unique": 2, "avg_len": 3.0},
    "Straße STRASSE": {"words": 2, "unique": 1, "avg_len": 6.5},
}

for text, expected in cases.items():
    actual = summarize(text)
    assert actual == expected, (text, expected, actual)

print(f"All {len(cases)} textstats checks passed.")
