from textstats import summarize

def check(label, got, expected):
    status = "OK  " if got == expected else "FAIL"
    print(f"{status} {label}: got={got!r} expected={expected!r}")

# 1. Any whitespace separator (hello=5, world=5, foo=3, bar=3 -> 16/4=4.0)
check("whitespace",
      summarize("hello\tworld\n\nfoo   bar"),
      {"words": 4, "unique": 4, "avg_len": 4.0})

# 2. Case-insensitive unique + punctuation stripping
check("case/punct",
      summarize('Dog. dog DOG "dog"'),
      {"words": 4, "unique": 1, "avg_len": 3.0})

# 3. Punctuation-only tokens are not words
check("punct only",
      summarize("word !!! ,,, ..."),
      {"words": 1, "unique": 1, "avg_len": 4.0})

# 4. Empty input must not raise
try:
    got = summarize("")
    check("empty", got, {"words": 0, "unique": 0, "avg_len": 0.0})
except Exception as e:
    print(f"FAIL empty: raised {type(e).__name__}: {e}")

# 5. Input with only punctuation
try:
    got = summarize("!!! ... ,,,")
    check("punct-only input", got, {"words": 0, "unique": 0, "avg_len": 0.0})
except Exception as e:
    print(f"FAIL punct-only input: raised {type(e).__name__}: {e}")

# 6. Leading/trailing punctuation stripped from each word (hello=5, world=5)
check("strip edges",
      summarize("(hello), world!"),
      {"words": 2, "unique": 2, "avg_len": 5.0})

# 7. avg_len rounding to 2 decimals
check("rounding",
      summarize("a b abc"),
      {"words": 3, "unique": 3, "avg_len": round((1 + 1 + 3) / 3, 2)})

# 8. Whitespace-only input
check("whitespace only",
      summarize(" \t\n  "),
      {"words": 0, "unique": 0, "avg_len": 0.0})

# 9. Internal punctuation kept for length, only edges stripped
check("internal punct",
      summarize("well-known word"),
      {"words": 2, "unique": 2, "avg_len": 7.0})

# 10. Mixed: 4x 'the' (The, THE, the!, the?) + 2x 'book' (book., BOOK) + 1 '...' discarded
check("mixed",
      summarize('  The THE\nthe!  the?\t...  book. BOOK  '),
      {"words": 6, "unique": 2, "avg_len": round((3 * 4 + 4 * 2) / 6, 2)})

# 11. Every punctuation char from the spec as edges: 12 words, all len 2
check("punct set",
      summarize("'hi' (yo) 'ab' \"cd\" (ef) 'gh' (ij) \"kl\" (mn) 'op' (qr) \"st\""),
      {"words": 12, "unique": 12, "avg_len": 2.0})
