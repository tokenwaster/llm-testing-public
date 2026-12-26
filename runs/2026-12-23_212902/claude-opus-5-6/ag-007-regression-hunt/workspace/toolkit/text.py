import re

# A run of letters, including any apostrophes inside it ("it's", "o'neill's").
_WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")


def title_case(s: str) -> str:
    return _WORD.sub(lambda m: m.group().capitalize(), s)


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
