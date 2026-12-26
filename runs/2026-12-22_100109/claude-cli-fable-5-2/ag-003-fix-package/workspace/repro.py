from textstats import summarize

cases = [
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \n\t ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("... !!! ?", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("the\tquick\nbrown   fox", {"words": 4, "unique": 4, "avg_len": 4.0}),
    ("Hello, world! Hello... (WORLD) -- ok", {"words": 6, "unique": 4, "avg_len": 4.0}),
    ("a bb ccc", {"words": 3, "unique": 3, "avg_len": 2.0}),
    ("It's 'quoted' it's", {"words": 3, "unique": 2, "avg_len": 4.67}),
    ("  leading and trailing  ", {"words": 3, "unique": 3, "avg_len": 6.0}),
]

failed = 0
for text, expected in cases:
    try:
        got = summarize(text)
    except Exception as e:  # noqa: BLE001
        got = f"RAISED {type(e).__name__}: {e}"
    ok = got == expected
    if ok and not isinstance(got["avg_len"], float):
        ok = False
    if not ok:
        failed += 1
    print("PASS" if ok else "FAIL", repr(text), "->", got, "" if ok else f"(expected {expected})")

print(f"{len(cases) - failed}/{len(cases)} passed")
raise SystemExit(1 if failed else 0)
