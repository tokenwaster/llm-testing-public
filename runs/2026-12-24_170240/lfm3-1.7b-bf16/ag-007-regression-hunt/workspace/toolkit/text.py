def title_case(s: str) -> str:
    return ' '.join(word[0].upper() + word[1:].lower() for word in s.split())


def snake_case(s: str) -> str:
    out = []
    for i, ch in enumerate(s):
        if ch.isupper() and i > 0:
            prev = s[i - 1]
            nxt = s[i + 1] if i + 1 < len(s) else ''
            if prev.islower() or nxt.islower():
                out.append('_')
        out.append(ch.lower())
    result = ''.join(out)
    return result.replace(" ", "_").replace("-", "_")


def truncate(s: str, limit: int) -> str:
    if len(s) <= limit:
        return s
    return s[: max(limit - 1, 0)] + "…"
