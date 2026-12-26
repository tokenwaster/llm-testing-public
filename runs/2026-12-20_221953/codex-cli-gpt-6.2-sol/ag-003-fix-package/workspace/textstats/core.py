
from .helpers import clean, tokenize


def summarize(text):
    tokens = tokenize(text)
    cleaned = [clean(t) for t in tokens]
    words = [c for c in cleaned if c]
    count = len(words)
    unique = len({word.casefold() for word in words})
    avg_len = round(sum(len(word) for word in words) / count, 2) if count else 0.0
    return {"words": count, "unique": unique, "avg_len": avg_len}
