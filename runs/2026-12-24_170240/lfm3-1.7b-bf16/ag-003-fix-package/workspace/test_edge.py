import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'textstats'))
from textstats.core import summarize

cases = [
    ("Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("  \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("!!!", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("one two three", {"words": 3, "unique": 3, "avg_len": round((4+3+5)/3, 2)}),
]
for text, expected in cases:
    got = summarize(text)
    print(f"{text!r}: {got} (expected {expected})")
