from wordstats import stats

CASES = [
    ("The cat_the dog2dog.\n\nDon't stop\n", (3, 8, "dog", 2)),
    ("b a B A", (1, 4, "a", 2)),
    ("", (0, 0, "-", 0)),
    ("123 _ !\n\n", (2, 0, "-", 0)),
    ("x y\r\ny\r\n", (2, 3, "y", 2)),
    ("caf\u00e9 caf", (1, 2, "caf", 2)),
]
for text, expected in CASES:
    assert stats(text) == expected, (text, stats(text), expected)
print("all passed")
