import traceback

from textstats import summarize

CASES = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \n\t ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... !!! ?", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("hello", {"words": 1, "unique": 1, "avg_len": 5.0}),
    ("The dog. the Dog", {"words": 4, "unique": 2, "avg_len": 3.0}),
    ("one\ttwo\nthree   four", {"words": 4, "unique": 4, "avg_len": 3.75}),
    ("a  b", {"words": 2, "unique": 2, "avg_len": 1.0}),
    ("Hi - there , hi!", {"words": 4, "unique": 3, "avg_len": 2.5}),
    ("(Hello), \"world\"; 'HELLO'", {"words": 3, "unique": 2, "avg_len": 5.0}),
    ("don't stop", {"words": 2, "unique": 2, "avg_len": 4.5}),
    ("ab abc abc", {"words": 3, "unique": 2, "avg_len": 2.67}),
    ("\n leading and trailing \r\n", {"words": 3, "unique": 3, "avg_len": 6.0}),
]

failed = 0
for text, expected in CASES:
    try:
        got = summarize(text)
    except Exception:
        got = "RAISED: " + traceback.format_exc().strip().splitlines()[-1]
    ok = got == expected
    if ok and not isinstance(got["avg_len"], float):
        ok = False
        got = f"{got} (avg_len is not a float)"
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'} {text!r}\n     expected {expected}\n     got      {got}")

print(f"\n{len(CASES) - failed}/{len(CASES)} passed")
