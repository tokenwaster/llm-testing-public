from textstats import summarize

cases = [
    ("empty", "", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("whitespace only", "   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("punct only", "... !!! ???", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("tabs/newlines", "a\tb\nc", {"words": 3, "unique": 3, "avg_len": 1.0}),
    ("multiple spaces", "a  b   c", {"words": 3, "unique": 3, "avg_len": 1.0}),
    ("case-insensitive unique", "Dog dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("punct stripped unique", "Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("mixed", "Hello, world! Hello", {"words": 3, "unique": 2, "avg_len": 5.0}),
    ("avg rounding", "aa bbb", {"words": 2, "unique": 2, "avg_len": 2.5}),
    # (hi) -> "hi" (2), 'there' -> "there" (5); mean = 3.5
    ("quotes/parens", "(hi) 'there'", {"words": 2, "unique": 2, "avg_len": 3.5}),
    ("leading/trailing ws", "  one two  ", {"words": 2, "unique": 2, "avg_len": 3.0}),
    ("punct between words", "a... ...b", {"words": 2, "unique": 2, "avg_len": 1.0}),
    # interior apostrophe kept: "don't" (5), "stop" (4); mean = 4.5
    ("interior punct kept", "don't stop", {"words": 2, "unique": 2, "avg_len": 4.5}),
    ("all same word mixed case+punct", "Hi! hi. (HI)",
     {"words": 3, "unique": 1, "avg_len": 2.0}),
    ("rounding to 2 decimals", "a bb ccc", {"words": 3, "unique": 3, "avg_len": 2.0}),
    ("rounding non-trivial", "a bb cccc", {"words": 3, "unique": 3, "avg_len": 2.33}),
]

fails = 0
for name, text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:
        got = f"RAISED {type(e).__name__}: {e}"
    ok = (
        got == expected
        and isinstance(got, dict)
        and set(got) == {"words", "unique", "avg_len"}
        and isinstance(got["words"], int)
        and isinstance(got["unique"], int)
        and isinstance(got["avg_len"], float)
    )
    if not ok:
        fails += 1
    print(f"{'PASS' if ok else 'FAIL'} {name:32} got={got} expected={expected}")

print(f"\n{fails} failure(s)")
assert fails == 0
print("ALL TESTS PASSED")
