from .helpers import clean, tokenize


def summarize(text):
    tokens = tokenize(text)
    cleaned = [clean(t) for t in tokens]
    # Drop tokens that were only punctuation (nothing left after stripping).
    words = [c for c in cleaned if c]
    if not words:
        return {"words": 0, "unique": 0, "avg_len": 0.0}
    unique = len(set(words))
    avg_len = round(sum(len(w) for w in words) / len(words), 2)
    return {"words": len(words), "unique": unique, "avg_len": avg_len}
