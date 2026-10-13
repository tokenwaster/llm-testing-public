import re

_SPLIT_KEEPING_SEPARATORS = re.compile(r"(\s+)")


def title_case(s: str) -> str:
    # Capitalize only the first letter of each word: str.title() would also
    # uppercase letters that follow apostrophes ("it's" -> "It'S").
    parts = []
    for chunk in _SPLIT_KEEPING_SEPARATORS.split(s):
        if not chunk:
            continue
        if chunk[0].isspace():
            parts.append(chunk)  # preserve whitespace runs
        else:
            parts.append(chunk[:1].upper() + chunk[1:].lower())
    return "".join(parts)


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
