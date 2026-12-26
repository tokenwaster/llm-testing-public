import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from textstats import summarize

cases = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \t\n  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("hello", {"words": 1, "unique": 1, "avg_len": 5.0}),
    ("hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("hello   world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("hello\tworld\nfoo", {"words": 3, "unique": 3, "avg_len": round((5 + 5 + 3) / 3, 2)}),
    ("Dog. dog DOG", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("... , ; : ! ? \" ' ( ) ...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("...dog...", {"words": 1, "unique": 1, "avg_len": 3.0}),
    ("a, b; c: d! e? f\" g' h( i)", {"words": 9, "unique": 9, "avg_len": 1.0}),
    ("don't stop", {"words": 2, "unique": 2, "avg_len": round((5 + 4) / 2, 2)}),
    ("One two two THREE three three",
     {"words": 6, "unique": 3, "avg_len": round((3 + 3 + 3 + 5 + 5 + 5) / 6, 2)}),
]

failed = 0
for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:
        got = f"{type(e).__name__}: {e}"
    ok = got == expected
    if ok:
        ok = (isinstance(got["words"], int) and isinstance(got["unique"], int)
              and isinstance(got["avg_len"], float))
    if not ok:
        failed += 1
    print(f"{'PASS' if ok else 'FAIL'} input={text!r}\n     got={got!r}\n     exp={expected!r}")

print(f"\n{failed} of {len(cases)} cases failed")
sys.exit(1 if failed else 0)
