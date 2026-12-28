def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}
    s = expr
    n = len(s)
    pos = 0

    def skip_ws() -> None:
        nonlocal pos
        while pos < n and s[pos] in " \t\r\n":
            pos += 1

    def is_digit(c: str) -> bool:
        return "0" <= c <= "9"

    def is_id_start(c: str) -> bool:
        return ("a" <= c <= "z") or ("A" <= c <= "Z") or c == "_"

    def is_id_char(c: str) -> bool:
        return is_id_start(c) or is_digit(c)

    def parse_expr() -> float:
        nonlocal pos
        skip_ws()
        val = parse_term()
        while True:
            skip_ws()
            if pos < n and s[pos] in "+-":
                op = s[pos]
                pos += 1
                rhs = parse_term()
                val = val + rhs if op == "+" else val - rhs
            else:
                break
        return val

    def parse_term() -> float:
        nonlocal pos
        skip_ws()
        val = parse_factor()
        while True:
            skip_ws()
            if pos < n and s[pos] in "*/%":
                op = s[pos]
                pos += 1
                rhs = parse_factor()
                if op == "*":
                    val = val * rhs
                elif op == "/":
                    if rhs == 0:
                        raise ValueError("division by zero")
                    val = val / rhs
                else:
                    if rhs == 0:
                        raise ValueError("modulo by zero")
                    val = val % rhs
            else:
                break
        return val

    def parse_factor() -> float:
        nonlocal pos
        skip_ws()
        if pos < n and s[pos] == "-":
            pos += 1
            return -parse_factor()
        return parse_power()

    def parse_power() -> float:
        nonlocal pos
        skip_ws()
        base = parse_atom()
        skip_ws()
        if pos < n and s[pos] == "^":
            pos += 1
            rhs = parse_factor()
            try:
                return base ** rhs
            except ZeroDivisionError:
                raise ValueError("zero base with negative exponent")
        return base

    def parse_atom() -> float:
        nonlocal pos
        skip_ws()
        if pos >= n:
            raise ValueError("unexpected end of expression")
        c = s[pos]
        if c == "(":
            pos += 1
            val = parse_expr()
            skip_ws()
            if pos >= n or s[pos] != ")":
                raise ValueError("unbalanced parentheses")
            pos += 1
            return val
        if is_digit(c):
            return parse_number()
        if is_id_start(c):
            return parse_variable()
        raise ValueError(f"unexpected character {c!r}")

    def parse_number() -> float:
        nonlocal pos
        start = pos
        while pos < n and is_digit(s[pos]):
            pos += 1
        if pos < n and s[pos] == ".":
            pos += 1
            while pos < n and is_digit(s[pos]):
                pos += 1
        return float(s[start:pos])

    def parse_variable() -> float:
        nonlocal pos
        start = pos
        while pos < n and is_id_char(s[pos]):
            pos += 1
        name = s[start:pos]
        if name not in variables:
            raise ValueError(f"unknown variable {name!r}")
        return float(variables[name])

    skip_ws()
    result = parse_expr()
    skip_ws()
    if pos != n:
        raise ValueError("malformed expression")
    return float(result)
