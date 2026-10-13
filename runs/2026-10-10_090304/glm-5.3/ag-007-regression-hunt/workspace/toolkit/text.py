import re

_WORD_START = re.compile(r"(^|[\s\-_])(\w)")


def title_case(s: str) -> str:
    # Capitalize the first letter of each word.  Apostrophes (and other
    # intra-word punctuation like digits) do NOT start a new word, so
    # "it's" -> "It's" rather than "It'S" (which str.title() produces).
    lowered = s.lower()
    return _WORD_START.sub(lambda m: m.group(1) + m.group(2).upper(), lowered)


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
