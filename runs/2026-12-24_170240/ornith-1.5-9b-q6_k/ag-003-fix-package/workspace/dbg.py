from textstats.helpers import tokenize, clean

tokens = tokenize("(only) punctuation")
print("tokens:", tokens)
for t in tokens:
    c = clean(t)
    print(f"  {t!r} -> {c!r} (len {len(c)})")
