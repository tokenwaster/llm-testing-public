import textstats

# Test cases
tests = [
    ("Hello world", {"words": 2, "unique": 2, "avg_len": 5.0}),
    ("Dog. dog", {"words": 2, "unique": 1, "avg_len": 3.0}),  # case-insensitive, punctuation stripped
    ("   ", {"words": 0, "unique": 0, "avg_len": 0.0}),
    ("one,two;three", {"words": 3, "unique": 3, "avg_len": 5.0}),  # no spaces split by whitespace? Actually tokenize splits by space only
]

for text, expected in tests:
    result = textstats.summarize(text)
    print(f"Input: {repr(text)}")
    print(f"  Got:   {result}")
    print(f"  Exp:   {expected}\n")
