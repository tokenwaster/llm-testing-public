from .helpers import clean, tokenize

_EMPTY_RESULT = {"words": 0, "unique": 0, "avg_len": 0.0}


def summarize(text):
    tokens = tokenize(text)
    # A token that is only punctuation cleans to "" and is not a word.
    words = [c for c in (clean(t) for t in tokens) if c]
    if not words:
        return dict(_EMPTY_RESULT)
    unique = len({w.lower() for w in words})
    avg_len = round(sum(len(w) for w in words) / len(words), 2)
    return {"words": len(words), "unique": unique, "avg_len": avg_len}
