def title_case(s: str) -> str:
    out = []
    cap_next = True
    for ch in s:
        if ch.isalpha():
            out.append(ch.upper() if cap_next else ch.lower())
            cap_next = False
        elif ch == "'" and not cap_next and out and out[-1].isalpha():
            # An apostrophe inside a word (e.g. "it's") does not start a new word.
            out.append(ch)
        else:
            out.append(ch.lower())
            cap_next = True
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
