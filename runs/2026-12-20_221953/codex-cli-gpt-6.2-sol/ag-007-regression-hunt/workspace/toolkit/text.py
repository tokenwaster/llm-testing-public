import re


def title_case(s: str) -> str:
    parts = re.split(r"([^\W\d_]+(?:['’][^\W\d_]+)+)", s)
    return "".join(
        part.capitalize() if index % 2 else part.title()
        for index, part in enumerate(parts)
    )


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
