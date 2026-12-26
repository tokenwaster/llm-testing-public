PUNCT = ".,;:!?\"'()"

def ref_summarize(text):
    tokens = text.split()
    cleaned = [t.strip(PUNCT).lower() for t in tokens]
    cleaned = [c for c in cleaned if c]
    words = len(cleaned)
    unique = len(set(cleaned))
    avg = round(sum(len(c) for c in cleaned) / words, 2) if words else 0.0
    return {"words": words, "unique": unique, "avg_len": avg}

import textstats

cases = [
    "Hello world",
    "Dog. dog DOG!",
    "a\tb\nc",
    "  multiple   spaces  ",
    "... !!! ???",
    "",
    "   ",
    "\n\t\n",
    "Hello, world.",
    "don't stop",
    "One two three four",
    "a.b.c",
    "(hi) there!",
    "!@#$ hello",
    "HELLO hello HeLLo",
    "one two one two three",
    "x",
    ".",
    "...word...",
    "word...word",
    "  spaced\t\ttabs\n\nnewlines  ",
    "abc def ghi jkl mno pqr stu vwx yz",
    "aaa bb c",
]
for c in cases:
    try:
        got = textstats.summarize(c)
    except Exception as e:
        got = "RAISED " + repr(e)
    exp = ref_summarize(c)
    flag = "OK " if got == exp else "DIFF"
    print(flag, repr(c), "got:", got, "exp:", exp)
