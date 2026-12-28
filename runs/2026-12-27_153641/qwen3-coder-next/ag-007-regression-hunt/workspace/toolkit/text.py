def title_case(s: str) -> str:
    words = s.split()
    result = []
    for word in words:
        if word:
            # Find first alphabetic character and capitalize it
            new_word = ""
            capitalized = False
            for ch in word:
                if ch.isalpha() and not capitalized:
                    new_word += ch.upper()
                    capitalized = True
                else:
                    new_word += ch.lower()
            result.append(new_word)
        else:
            result.append(word)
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
