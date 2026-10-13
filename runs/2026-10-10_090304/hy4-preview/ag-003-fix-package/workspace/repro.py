import traceback
from textstats import summarize

cases = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("!!! ... ,,,", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("a\tb\nc   d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("Dog. dog DOG,", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ('"Hello," he said.', {"words": 3, "unique": 3, "avg_len": 3.67}),
    ("The cat sat on the mat.", {"words": 6, "unique": 5, "avg_len": 2.83}),
    ("hello   world\thello\nHELLO!", {"words": 4, "unique": 2, "avg_len": 5.0}),
    ("a bb ccc", {"words": 3, "unique": 3, "avg_len": 2.0}),
]

fails = 0
for text, expected in cases:
    try:
        got = summarize(text)
    except Exception:
        fails += 1
        print("EXC ", repr(text))
        traceback.print_exc()
        continue
    ok = got == expected
    fails += not ok
    print("ok  " if ok else "FAIL", repr(text), "->", got, "" if ok else f"(expected {expected})")

print("\nFAILURES:", fails)
