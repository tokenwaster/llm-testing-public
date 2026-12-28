import re


def title_case(s: str) -> str:
    # Python's s.title() capitalizes letters following apostrophes (e.g. "it's" -> "It'S").
    def capitalize_word(match):
        word = match.group(0)
        return word[0].upper() + word[1:].lower()

    return re.sub(r"[a-zA-Z]+('[a-zA-Z]+)*", capitalize_word, s)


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
