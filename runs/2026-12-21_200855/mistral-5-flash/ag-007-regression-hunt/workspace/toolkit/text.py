def title_case(s: str) -> str:
    # Capitalize the first letter of each whitespace-delimited word and
    # lowercase the rest. Apostrophes do NOT start a new word, so
    # "it's" -> "It's" (unlike str.title(), which gives "It'S").
    out = []
    for i, ch in enumerate(s):
        if i == 0 or s[i - 1].isspace():
            out.append(ch.upper())
        else:
            out.append(ch.lower())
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
