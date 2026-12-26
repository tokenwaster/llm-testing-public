def title_case(s: str) -> str:
    out = []
    at_word_start = True
    for ch in s:
        if ch.isalpha():
            out.append(ch.upper() if at_word_start else ch.lower())
            at_word_start = False
        else:
            out.append(ch)
            # An apostrophe joins letters into one word, so it never starts
            # a new word ("it's" -> "It's", "o'neill's" -> "O'neill's").
            at_word_start = ch != "'"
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
