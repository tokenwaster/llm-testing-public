"""Quick reproduction of the spec violations (run before/after the fix)."""
from textstats import summarize

CASES = [
    ("simple", "Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    # one=3 two=3 three=5 four=4 -> 15/4 = 3.75
    ("whitespace", "  one\t\ttwo\nthree   four ", {"words": 4, "unique": 4, "avg_len": 3.75}),
    ("case/punct", "Dog. dog DOG, cat!", {"words": 4, "unique": 2, "avg_len": 3.0}),
    ("only punctuation", "... !? ()", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("empty", "", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("whitespace only", " \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    # Hi(2) hi(2) bye(3) -> 7/3 = 2.33
    ("mixed", "'Hi', hi; \"bye\"...", {"words": 3, "unique": 2, "avg_len": 2.33}),
    ("all whitespace kinds", "a\rb\vc\fd\u00a0d", {"words": 5, "unique": 4, "avg_len": 1.0}),
    ("nested quotes/parens", '("Wow!") WOW; \'wow?\'', {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("punctuation between words", "a...b b", {"words": 2, "unique": 2, "avg_len": 3.0}),
    ("repeated punctuation-only tokens", ". , ; : ! ? \" ' ( ) ---", {"words": 1, "unique": 1, "avg_len": 3.0}),
    ("rounding", "a bb", {"words": 2, "unique": 2, "avg_len": 1.5}),
    ("longer rounding", "abcd e", {"words": 2, "unique": 2, "avg_len": 2.5}),
    ("case-insensitive unicode", "Straße STRASSE", {"words": 2, "unique": 2, "avg_len": 6.5}),
    ("accented case", "ÉCOLE école", {"words": 2, "unique": 1, "avg_len": 5.0}),
    ("punct only one token", "!!!", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("punct mixed into words", "Hi, WORLD!!!\n\tworld?", {"words": 3, "unique": 2, "avg_len": 4.0}),
]

failed = 0
for name, text, expected in CASES:
    try:
        got = summarize(text)
    except Exception as exc:  # noqa: BLE001
        got = f"RAISED {type(exc).__name__}: {exc}"
    ok = got == expected
    failed += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: got {got!r}, expected {expected!r}")

print(f"\n{failed} of {len(CASES)} cases failed")
assert failed == 0, "spec violations remain"
