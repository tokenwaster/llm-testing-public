from .helpers import clean, tokenize


def summarize(text):
    tokens = tokenize(text)
    cleaned = [clean(t) for t in tokens]
    words = []
    unique = set()
    total_len = 0
    for c in cleaned:
        if c:  # non-empty after stripping punctuation
            words.append(c)
            unique.add(c.lower())
            total_len += len(c)
    if not words:
        return {"words": 0, "unique": 0, "avg_len": 0.0}
    avg_len = round(total_len / len(words), 2)
    return {"words": len(words), "unique": len(unique), "avg_len": avg_len}
