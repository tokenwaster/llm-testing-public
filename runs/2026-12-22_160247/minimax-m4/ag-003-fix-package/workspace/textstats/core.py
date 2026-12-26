from .helpers import clean, tokenize


def summarize(text):
    words = [clean(t) for t in tokenize(text)]
    # Tokens that are only punctuation clean down to "" and are not words.
    words = [w for w in words if w]

    if not words:
        return {"words": 0, "unique": 0, "avg_len": 0.0}

    avg_len = round(sum(len(w) for w in words) / len(words), 2)
    return {"words": len(words), "unique": len(set(words)), "avg_len": avg_len}
