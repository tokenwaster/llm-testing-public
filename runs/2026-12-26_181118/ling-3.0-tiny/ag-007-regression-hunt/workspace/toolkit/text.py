def title_case(s: str) -> str:
    result = []
    prev_lower = True
    for i, ch in enumerate(s):
        if ch.isalpha() and prev_lower:
            result.append(ch.upper())
            prev_lower = False
        elif ch.isalpha():
            result.append(ch.lower())
            prev_lower = True
        else:
            result.append(ch)
            prev_lower = False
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
