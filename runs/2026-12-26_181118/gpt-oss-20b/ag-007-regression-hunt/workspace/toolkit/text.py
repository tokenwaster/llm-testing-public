def title_case(s: str) -> str:
    """Return a string with each word capitalized, handling apostrophes correctly.

    The built‑in :py:meth:`str.title` method treats an apostrophe as a word
    separator, which produces ``It'S`` instead of the expected ``It's``.  This
    helper splits on whitespace, then capitalises the first alphabetic
    character of each token while preserving any internal apostrophes.
    """
    words = s.split()
    out_words = []
    for w in words:
        # Find first alphabetic char to capitalize
        idx = None
        for i, ch in enumerate(w):
            if ch.isalpha():
                idx = i
                break
        if idx is not None:
            w = w[:idx] + w[idx].upper() + w[idx+1:].lower()
        out_words.append(w)
    return " ".join(out_words)


def snake_case(s: str) -> str:
    out = []
    for i, ch in enumerate(s):
        if ch.isupper() and i > 0 and (s[i - 1].islower()
                                       or (i + 1 < len(s)
                                           and s[i + 1].islower())):
            out.append("_")
        out.append(ch.lower())
    return "".join(out).replace(" ", "_").replace("-", "_")


def truncate(s: str, limit: int) -> str:
    if len(s) <= limit:
        return s
    return s[: max(limit - 1, 0)] + "…"
