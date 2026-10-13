from textstats import summarize

cases = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \n\t  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... !!!", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... !!! cat", {"words": 1, "unique": 1, "avg_len": 3.0}),
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    # 5+5+5 = 15 / 3 = 5.0
    ("Hello,\tworld!\nhello", {"words": 3, "unique": 2, "avg_len": 5.0}),
    ("one two  three", {"words": 3, "unique": 3, "avg_len": 3.67}),
    ("a'b (c) d?", {"words": 3, "unique": 3, "avg_len": 1.67}),
    ("don't  stop.\nNow!", {"words": 3, "unique": 3, "avg_len": 4.0}),
    ("A A a", {"words": 3, "unique": 1, "avg_len": 1.0}),
    # 5 + 11 = 16 / 2 = 8.0
    ("SNAKE snake_SNAKE", {"words": 2, "unique": 2, "avg_len": 8.0}),
    # multi-punctuation wrap: '!"', "(...)", ",'"
    ('hi!" (Yo) ,"yo', {"words": 3, "unique": 2, "avg_len": 2.0}),
    ('".;:"', {"words": 0, "unique": 0, "avg_len": 0.0}),
]

ok = True
for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:
        ok = False
        print(f"FAIL {text!r}: raised {type(e).__name__}: {e}")
        continue
    if got != expected:
        ok = False
        print(f"FAIL {text!r}: got {got}, expected {expected}")
    else:
        print(f"ok   {text!r}: {got}")

# sanity: return types
r = summarize("cat")
assert isinstance(r["words"], int) and isinstance(r["unique"], int) and isinstance(r["avg_len"], float)
print("types ok")
print("ALL PASS" if ok else "FAILURES REMAIN")
