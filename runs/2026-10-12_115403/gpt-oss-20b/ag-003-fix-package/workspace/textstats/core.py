from .helpers import clean, tokenize

def summarize(text):
    tokens = tokenize(text)
    cleaned = [clean(t) for t in tokens]
    words = [c for c in cleaned if c]
    # case-insensitive unique
    unique = len(set(w.lower() for w in words))
    avg_len = 0.0
    if words:
        avg_len = round(sum(len(w) for w in words) / len(words), 2)
    return {"words": len(words), "unique": unique, "avg_len": avg_len}
