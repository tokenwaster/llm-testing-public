from textstats import summarize

tests = [
    "A\u00a0b",                # non-breaking space whitespace
    "  ',;'  words  ",         # punctuation-only token mixed with a word
    "One two three four five", # rounding check
    "a, b; c: d! e? (f) \"g\" 'h'",
]
for t in tests:
    r = summarize(t)
    print(repr(t), "->", r,
          "| keys", tuple(r), "| avg_len type", type(r["avg_len"]).__name__)

# rounding behaviour
print(summarize("aa bbb cccc"))  # mean (2+3+4)/3 = 3.0
print(summarize("a bb ccc"))     # mean 2.0
print(summarize("ab c"))         # mean 1.5
