from textstats.core import summarize

cases = [
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),
    ("Hello, world!", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("a a b", {"words": 3, "unique": 2, "avg_len": 1.0}),
    ("", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("...", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("  tab\nnewline multiple \t spaces  ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("Punctuation... ignored? !", {"words": 2, "unique": 2, "avg_len": 18.0}),
]
for text, expected in cases:
    result = summarize(text)
    print(text, "->", result)
    assert result["words"] == expected["words"], (text, result, expected)
    assert result["unique"] == expected["unique"], (text, result, expected)
    assert result["avg_len"] == expected["avg_len"], (text, result, expected)
print("All tests passed")
