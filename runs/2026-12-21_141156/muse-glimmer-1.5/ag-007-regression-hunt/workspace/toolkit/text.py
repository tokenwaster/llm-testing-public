def title_case(s: str) -> str:
    out = []
    for i, ch in enumerate(s):
        if ch.isalpha():
            # Capitalize only at start of a word; apostrophes do not start a new word.
            if i == 0 or (not s[i - 1].isalpha() and s[i - 1] != "'"):
                out.append(ch.upper())
            else:
                out.append(ch.lower())
        else:
            out.append(ch)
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
