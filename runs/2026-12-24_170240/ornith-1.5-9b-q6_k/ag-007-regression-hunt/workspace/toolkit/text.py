def title_case(s: str) -> str:
    result = []
    for w in s.split():
        parts = w.split("'")
        result.append(parts[0].capitalize() + "'".join(p.lower() for p in parts[1:]))
    return " ".join(result)
