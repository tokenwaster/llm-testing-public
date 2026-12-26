def title_case(s: str) -> str:
    out = []
    prev = ""
    for ch in s:
        if ch.isalpha():
            boundary = prev == "" or not prev.isalpha()
            if boundary and prev != "'":
                out.append(ch.upper())
            else:
                out.append(ch.lower())
        else:
            out.append(ch)
        prev = ch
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
