def title_case(s: str) -> str:
    res = ""
    capitalize_next = True
    for char in s:
        if char.isalpha():
            if capitalize_next:
                res += char.upper()
                capitalize_next = False
            else:
                res += char
        elif char.isspace():
            res += char
            capitalize_next = True
        elif char == "'":
            res += char
            capitalize_next = False
        else:
            res += char
            capitalize_next = True
    return res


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
