from textstats import summarize

cases = [
    ("", (0, 0, 0.0)),
    ("   \n\t ", (0, 0, 0.0)),
    ("... !? ()", (0, 0, 0.0)),
    ("Dog. dog DOG", (3, 1, 3.0)),
    ("a\tbb\n\nccc   a", (4, 3, 1.75)),
    ("'Hi,' -- (there)!", (3, 3, 3.0)),
]
failed = 0
for text, (w, u, a) in cases:
    expected = {"words": w, "unique": u, "avg_len": a}
    try:
        got = summarize(text)
    except Exception as e:
        got = repr(e)
    if got != expected:
        failed += 1
        print("FAIL", repr(text), got, "expected", expected)
print(failed, "failures")
