def title_case(s: str) -> str:
    words = s.split(" ")
    result = []
    for word in words:
        if not word:
            result.append(word)
            continue
        # Capitalize first letter, lowercase the rest, but preserve
        # apostrophe-connected lowercase letters (e.g. "It's", "O'neill's")
        out = []
        for i, ch in enumerate(word):
            if i == 0:
                out.append(ch.upper())
            elif ch == "'":
                out.append(ch)
            elif i > 0 and word[i - 1] == "'":
                out.append(ch.lower())
            else:
                out.append(ch.lower())
        result.append("".join(out))
    return " ".join(result)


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
