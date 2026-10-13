from textstats import summarize

# Each expected value hand-computed from the spec:
#   words   = tokens that are non-empty after stripping leading/trailing
#             punctuation in ".,;:!?"'()"
#   unique  = distinct lowered words
#   avg_len = mean length of cleaned words, rounded to 2 dp
CASES = [
    # empty / no words -> must not raise
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... !!! () ;;;", {"words": 0, "unique": 0, "avg_len": 0.0}),
    # basic
    ("one two three", {"words": 3, "unique": 3, "avg_len": 3.67}),   # 11/3
    ("a b c a", {"words": 4, "unique": 3, "avg_len": 1.0}),
    # case-insensitive uniqueness + punctuation stripping
    ("Dog. dog DOG cat", {"words": 4, "unique": 2, "avg_len": 3.0}),  # 3+3+3+3
    ("(Hello), \"world\"!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("'quoted'", {"words": 1, "unique": 1, "avg_len": 6.0}),
    ("Hello, HELLO: hello? hello!", {"words": 4, "unique": 1, "avg_len": 5.0}),
    # any whitespace as separator (tabs, newlines, runs of spaces, \r)
    ("hello\tworld\nagain  spaced", {"words": 4, "unique": 4, "avg_len": 5.25}),  # 21/4
    ("\n\tone two\tthree\r\n", {"words": 3, "unique": 3, "avg_len": 3.67}),      # 11/3
    # apostrophe inside a word is kept (only leading/trailing stripped)
    ("don't stop", {"words": 2, "unique": 2, "avg_len": 4.5}),  # 5+4
    ("'don't'", {"words": 1, "unique": 1, "avg_len": 5.0}),
    # punctuation-only tokens mixed with real words don't count
    ("Hi . , there ;", {"words": 2, "unique": 2, "avg_len": 3.5}),  # (2+5)/2
    ("...word...", {"words": 1, "unique": 1, "avg_len": 4.0}),
    # single word / rounding
    ("Single", {"words": 1, "unique": 1, "avg_len": 6.0}),
    ("ab", {"words": 1, "unique": 1, "avg_len": 2.0}),
    ("abc abcd", {"words": 2, "unique": 2, "avg_len": 3.5}),
    ("a bb ccc", {"words": 3, "unique": 3, "avg_len": 2.0}),
    # unique <= words always; punctuation-only tokens never inflate counts
    ("!!! ??? ...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("a! a? a. A", {"words": 4, "unique": 1, "avg_len": 1.0}),
]

fails = 0
for text, expected in CASES:
    try:
        got = summarize(text)
    except Exception as e:
        got = f"EXCEPTION {type(e).__name__}: {e}"
    ok = got == expected
    if not ok:
        fails += 1
    print(f"{'OK ' if ok else 'FAIL'} {text!r:32} -> {got}   (expected {expected})")

# shape / type checks
r = summarize("Dog. dog DOG cat")
assert isinstance(r, dict) and set(r) == {"words", "unique", "avg_len"}, r
assert isinstance(r["words"], int) and not isinstance(r["words"], bool)
assert isinstance(r["unique"], int) and not isinstance(r["unique"], bool)
assert isinstance(r["avg_len"], float)
assert summarize("") == {"words": 0, "unique": 0, "avg_len": 0.0}
print("\nShape/types OK:", r)

print("\nALL PASS" if fails == 0 else f"\n{fails} FAILURES")
raise SystemExit(1 if fails else 0)
