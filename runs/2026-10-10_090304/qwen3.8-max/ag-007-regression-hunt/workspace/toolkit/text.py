import re


def title_case(s: str) -> str:
    # Capitalize the first character of every whitespace-separated word and
    # lowercase the rest.  Unlike str.title(), apostrophes (and other
    # non-space characters) do not start a new word, so "it's" -> "It's".
    def _cap(match):
        word = match.group(0)
        return word[0].upper() + word[1:].lower()

    return re.sub(r"\S+", _cap, s)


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
