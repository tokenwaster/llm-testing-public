"""Property-style differential check against an independent reference impl."""
import sys, os, random, string
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from textstats import summarize

PUNCT = ".,;:!?\"'()"


def reference(text):
    words = []
    for tok in text.split():
        w = tok.strip(PUNCT)
        if w:
            words.append(w)
    if not words:
        return {"words": 0, "unique": 0, "avg_len": 0.0}
    return {"words": len(words),
            "unique": len({w.lower() for w in words}),
            "avg_len": round(sum(map(len, words)) / len(words), 2)}


random.seed(1234)
alphabet = string.ascii_letters + string.digits + PUNCT + " \t\n\r\x0b\x0c"
inputs = ["", " ", "\t\n", "a", "A"]
for _ in range(3000):
    inputs.append("".join(random.choice(alphabet) for _ in range(random.randint(0, 40))))
# targeted: punctuation-only tokens, mixed case, odd whitespace, unicode
extra = string.punctuation + "ÀéßΩЖ«»\U0001F600"
for _ in range(3000):
    inputs.append("".join(random.choice(extra) for _ in range(random.randint(0, 40))))
for _ in range(3000):
    toks = []
    for _ in range(random.randint(0, 6)):
        if random.random() < 0.3:
            toks.append("".join(random.choice(PUNCT) for _ in range(random.randint(1, 4))))
        else:
            core = "".join(random.choice(string.ascii_letters + string.digits)
                           for _ in range(random.randint(1, 6)))
            pad = "".join(random.choice(PUNCT) for _ in range(random.randint(0, 2)))
            core = random.choice([core, pad + core, core + pad, pad + core + pad])
            if random.random() < 0.5:
                core = core.upper()
            toks.append(core)
    inputs.append(random.choice([" ", "\t", "\n", "  ", "\n\t "]).join(toks))

bad = 0
for t in inputs:
    got, exp = summarize(t), reference(t)
    if got != exp:
        bad += 1
        if bad <= 10:
            print("MISMATCH", repr(t), "got", got, "exp", exp)
print(f"{len(inputs)} random inputs checked, {bad} mismatches")
sys.exit(1 if bad else 0)
