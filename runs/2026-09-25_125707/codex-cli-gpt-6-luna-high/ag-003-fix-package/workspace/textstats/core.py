
from .helpers import clean, tokenize


def summarize(text):
    tokens = tokenize(text)
    words = [clean(t) for t in tokens]
    words = [word for word in words if word]
    unique = len({word.casefold() for word in words})
    avg_len = round(sum(len(word) for word in words) / len(words), 2) if words else 0.0
    return {"words": len(words), "unique": unique, "avg_len": avg_len}
