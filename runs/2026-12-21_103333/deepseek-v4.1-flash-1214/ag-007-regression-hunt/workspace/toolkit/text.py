def title_case(s: str) -> str:
    # `str.title()` treats punctuation such as "'" as a word boundary, which
    # wrongly produces "It'S". Capitalize whitespace-delimited words instead.
    out = []
    i = 0
    n = len(s)
    while i < n:
        if s[i].isspace():
            out.append(s[i])
            i += 1
            continue
        j = i
        while j < n and not s[j].isspace():
            j += 1
        out.append(s[i].upper() + s[i + 1:j].lower())
        i = j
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
