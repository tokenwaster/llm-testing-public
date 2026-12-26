"""Randomized differential test against an independent spec implementation."""
import random
import re
from textstats import summarize

PUNCT = ".,;:!?\"'()"


def reference(text):
    # Independent implementation: regex whitespace split + manual strip loop.
    raw = re.split(r"\s+", text.strip())
    words = []
    for tok in raw:
        if not tok:
            continue
        s, e = 0, len(tok)
        while s < e and tok[s] in PUNCT:
            s += 1
        while e > s and tok[e - 1] in PUNCT:
            e -= 1
        if e > s:
            words.append(tok[s:e])
    if not words:
        return {"words": 0, "unique": 0, "avg_len": 0.0}
    return {
        "words": len(words),
        "unique": len({w.lower() for w in words}),
        "avg_len": round(sum(map(len, words)) / len(words), 2),
    }


random.seed(1234)
alphabet = list("abcXYZ.,;:!?\"'()") + [" ", " ", "\t", "\n", "  ", "\r"]
for i in range(5000):
    text = "".join(random.choice(alphabet) for _ in range(random.randint(0, 60)))
    got, expected = summarize(text), reference(text)
    if got != expected:
        print("MISMATCH", repr(text), got, expected)
        raise SystemExit(1)
print("5000 randomized cases matched the reference implementation")
