from textstats import summarize

cases = [
    ("The dog. the Dog", {"words": 4, "unique": 2, "avg_len": 3.0}),
    ("a\tb\nc  d", {"words": 4, "unique": 4, "avg_len": 1.0}),
    ("hello -- world ... !!", None),
    ("hi ... !!", {"words": 1, "unique": 1, "avg_len": 2.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("   \n\t ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("?! ...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ('"Dog." dog (DOG)', {"words": 3, "unique": 1, "avg_len": 3.0}),
]
for text, want in cases:
    try:
        got = summarize(text)
    except Exception as e:
        got = f"RAISED {type(e).__name__}: {e}"
    status = "" if want is None else ("OK" if got == want else f"FAIL want {want}")
    print(repr(text), "->", got, status)
