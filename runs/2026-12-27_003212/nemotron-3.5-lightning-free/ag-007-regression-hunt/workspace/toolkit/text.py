def title_case(s: str) -> str:
    result = []
    word_start = True
    for i, ch in enumerate(s):
        if ch == " ":
            result.append(ch)
            word_start = True
        elif word_start:
            result.append(ch.upper())
            word_start = False
        else:
            result.append(ch.lower())
    return "".join(result)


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
