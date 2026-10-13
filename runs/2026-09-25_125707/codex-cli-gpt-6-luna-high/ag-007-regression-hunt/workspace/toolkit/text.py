def title_case(s: str) -> str:
    titled = s.title()
    chars = list(titled)
    for i, ch in enumerate(chars[:-1]):
        if ch in "'’":
            chars[i + 1] = chars[i + 1].lower()
    return "".join(chars)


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
