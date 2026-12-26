from textstats import summarize

def expected(text):
    tokens = text.split()
    clean_words = []
    for t in tokens:
        c = t.strip(".,;:!?\"'()")
        if c:
            clean_words.append(c)
    if not clean_words:
        return {"words": 0, "unique": 0, "avg_len": 0.0}
    uniq = len({w.lower() for w in clean_words})
    avg = round(sum(len(w) for w in clean_words) / len(clean_words), 2)
    return {"words": len(clean_words), "unique": uniq, "avg_len": avg}

cases = [
    "A dog. dog B",
    "Hello, world!",
    "",
    "   ",
    "one two three",
    "Dog. dog",
    "    \t\n\tdog\ndog",
    "garbage!!',?",
    "Punctuation: ...;",
    "a b c",
    "x y x",
]

for text in cases:
    r = summarize(text)
    e = expected(text)
    ok = "OK " if r == e else "FAIL"
    print(ok, repr(text), "->", r, "expected", e)
