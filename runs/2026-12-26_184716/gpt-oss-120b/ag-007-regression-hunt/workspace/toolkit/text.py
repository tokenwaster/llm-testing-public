def title_case(s: str) -> str:
    """Convert *s* to title case.

    This implementation capitalises the first character of each whitespace‑separated
    word and lower‑cases the rest. It differs from ``str.title`` which also
    capitalises characters after an apostrophe (e.g. ``"it's"`` becomes
    ``"It'S"``). The custom logic preserves the case of characters following an
    apostrophe, matching the expected behaviour of the test suite.
    """
    # Split on whitespace to handle multiple spaces uniformly.
    words = s.split()
    titled = []
    for word in words:
        if not word:
            titled.append("")
            continue
        lower = word.lower()
        titled.append(lower[0].upper() + lower[1:])
    return " ".join(titled)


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
