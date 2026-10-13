def title_case(s: str) -> str:
    words = s.split(' ')
    result = []
    for w in words:
        if not w:
            result.append('')
            continue
        lower = w.lower()
        capitalized = lower[0].upper() + lower[1:] if lower else ''
        result.append(capitalized)
    return ' '.join(result)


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
