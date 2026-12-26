def title_case(s: str) -> str:
    """Title-case a string, treating apostrophes as part of a word.

    Unlike :meth:`str.title`, an apostrophe does not start a new word, so
    "it's" becomes "It's" rather than "It'S".
    """
    out = []
    at_word_start = True
    for ch in s:
        if ch.isalpha():
            out.append(ch.upper() if at_word_start else ch.lower())
            at_word_start = False
        elif ch in "'’":
            # Part of the current word: keep it, and keep the current state.
            out.append(ch)
        else:
            out.append(ch)
            at_word_start = True
    return "".join(out)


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
