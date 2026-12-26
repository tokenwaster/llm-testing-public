from textstats import summarize

tests = [
    ("Dog. and dog", {"words": 3, "unique": 2, "avg_len": 3.0}),
    ("Hello\tworld\nfoo", {"words": 3, "unique": 3, "avg_len": round(13/3, 2)}),
    ("multiple   spaces", {"words": 2, "unique": 2, "avg_len": 7.0}),
    ("...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("A \"quoted\" dog", {"words": 3, "unique": 3, "avg_len": round(10/3, 2)}),
    ("(only) punctuation", {"words": 2, "unique": 2, "avg_len": round(15/2, 2)}),
    ("Hello, world!  Foo.", {"words": 3, "unique": 3, "avg_len": round(13/3, 2)}),
    ("The THE the", {"words": 3, "unique": 1, "avg_len": 3.0}),
    ("UPPER lower Mixed.", {"words": 3, "unique": 3, "avg_len": 5.0}),
    ("   ", {"words": 0, "unique": 0, "avg_len": 0.0}),
]

all_ok = True
for text, expected in tests:
    try:
        got = summarize(text)
    except Exception as e:
        print(f"INPUT={text!r} RAISED {type(e).__name__}: {e}")
        all_ok = False
        continue
    ok = got == expected
    all_ok = all_ok and ok
    print(f"{'OK ' if ok else 'FAIL'} INPUT={text!r}\n    expected={expected}\n    got     ={got}")

print("\nALL PASS" if all_ok else "\nSOME FAILED")
