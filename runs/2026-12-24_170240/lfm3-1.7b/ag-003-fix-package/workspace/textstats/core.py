from .helpers import clean, tokenize, PUNCT


def summarize(text):
    tokens = tokenize(text)
    cleaned = [clean(t) for t in tokens]
    words = [w.lower() for w in cleaned if w and not all(ch in PUNCT for ch in w)]
    unique = len(set(words))
    avg_len = round(sum(len(w) for w in words) / len(words), 2) if words else 0.0
    return {"words": len(words), "unique": unique, "avg_len": avg_len}
