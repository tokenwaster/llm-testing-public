def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}
    try:
        s = expr.replace(" ", "")
        s = s.replace("^", "**")
        result = eval(s, {}, variables)
        return float(result)
    except Exception:
        raise ValueError("malformed expression")
