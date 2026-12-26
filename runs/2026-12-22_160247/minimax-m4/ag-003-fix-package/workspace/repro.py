from textstats import summarize

CASES = [
    # (input, expected)
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \n\t ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    (". . . !?", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("hello\tworld\nagain", {"words": 3, "unique": 3, "avg_len": 5.0}),
    ("a  b   c", {"words": 3, "unique": 3, "avg_len": 1.0}),
    ("  leading and trailing  ", {"words": 3, "unique": 3, "avg_len": 6.0}),
    ("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ('(dog) "dog" \'dog\'', {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("dog...dog", {"words": 1, "unique": 1, "avg_len": 9.0}),  # interior punct kept
    ("hi -- bye", {"words": 3, "unique": 3, "avg_len": 2.33}),  # "--" is a word
    ("one, two; two! ... three", {"words": 4, "unique": 3, "avg_len": 3.5}),
    ("don't", {"words": 1, "unique": 1, "avg_len": 5.0}),
    ("a b a b", {"words": 4, "unique": 2, "avg_len": 1.0}),
]

failures = 0
for text, expected in CASES:
    try:
        got = summarize(text)
    except Exception as exc:  # noqa: BLE001
        got = f"RAISED {type(exc).__name__}: {exc}"
    status = "OK " if got == expected else "FAIL"
    if status == "FAIL":
        failures += 1
    print(f"{status} {text!r:30} expected={expected} got={got}")

res = summarize("hello world")
assert isinstance(res, dict) and set(res) == {"words", "unique", "avg_len"}, res
assert isinstance(res["words"], int) and isinstance(res["unique"], int), res
assert isinstance(res["avg_len"], float), res
print("\ntype checks passed")

print(f"\n{failures} failing case(s) out of {len(CASES)}")
