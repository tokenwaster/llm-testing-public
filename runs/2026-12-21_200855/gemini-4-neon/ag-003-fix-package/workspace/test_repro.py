import textstats

cases = [
    ("empty", "", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("whitespace", "   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("punct_only", "... !? ()", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("whitespace_types", "one\ttwo\nthree   four", {"words": 4, "unique": 4, "avg_len": 3.75}),
    ("case_and_punct", 'Dog. dog, (DOG)! "dog"', {"words": 4, "unique": 1, "avg_len": 3.0}),
    ("rounding", "a b cc", {"words": 3, "unique": 3, "avg_len": 1.33}),
    ("punct_token_ignored", "hello ... world!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("internal_punct", "don't Don't", {"words": 2, "unique": 1, "avg_len": 5.0}),
]

failures = 0
for name, text, expected in cases:
    try:
        actual = textstats.summarize(text)
    except Exception as e:
        print(f"FAIL [{name}]: raised {type(e).__name__}: {e}")
        failures += 1
        continue
    if actual != expected or not isinstance(actual["avg_len"], float):
        print(f"FAIL [{name}]: expected {expected}, got {actual}")
        failures += 1
    else:
        print(f"PASS [{name}]: {actual}")

print(f"\nTotal failures: {failures}")
