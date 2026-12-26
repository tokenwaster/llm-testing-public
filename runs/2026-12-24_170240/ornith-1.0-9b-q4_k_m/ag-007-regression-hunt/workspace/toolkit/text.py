def title_case(s: str) -> str:
    result = []
    prev_boundary = True
    prev_apostrophe = False
    for i, ch in enumerate(s):
        if ch == "'":
            result.append(ch)
            prev_apostrophe = True
            prev_boundary = False
            continue
        if ch.isalpha():
            if prev_boundary and not prev_apostrophe:
                result.append(ch.upper())
            else:
                result.append(ch.lower())
            prev_boundary = False
            prev_apostrophe = False
        else:
            result.append(ch)
            prev_boundary = True
            prev_apostrophe = False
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
