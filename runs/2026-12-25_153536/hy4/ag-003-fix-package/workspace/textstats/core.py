from .helpers import clean, tokenize


def summarize(text):
    tokens = tokenize(text)
    # Strip leading/trailing punctuation; tokens made only of punctuation
    # clean to "" and are not counted as words at all.
    cleaned = [clean(t) for t in tokens]
    words = [c for c in cleaned if c]
    if not words:
        return {"words": 0, "unique": 0, "avg_len": 0.0}
    # Uniqueness is case-insensitive, but lengths are measured on the
    # cleaned words themselves.
    unique = len({w.lower() for w in words})
    avg_len = round(sum(len(w) for w in words) / len(words), 2)
    return {"words": len(words), "unique": unique, "avg_len": avg_len}
