import re

# A "word" is a run of letters/digits (not underscores) that may contain
# apostrophes.  Unlike str.title(), an apostrophe must NOT start a new word,
# so "it's" becomes "It's" instead of "It'S".
_WORD_RE = re.compile(r"(?:[^\W_]|')+", re.UNICODE)


def _capitalize(match):
    word = match.group(0)
    first = 0
    while first < len(word) and not word[first].isalpha():
        first += 1
    if first == len(word):
        return word
    return word[:first] + word[first].upper() + word[first + 1:].lower()


def title_case(s: str) -> str:
    return _WORD_RE.sub(_capitalize, s)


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
