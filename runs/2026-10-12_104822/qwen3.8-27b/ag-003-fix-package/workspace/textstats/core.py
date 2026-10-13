from .helpers import clean, tokenize


def summarize(text):
    tokens = tokenize(text)
    words = [w for w in (clean(t).lower() for t in tokens) if w]
    if not words:
        return {"words": 0, "unique": 0, "avg_len": 0.0}
    unique = len(set(words))
    avg_len = round(sum(len(w) for w in words) / len(words), 2)
    return {"words": len(words), "unique": unique, "avg_len": avg_len}
