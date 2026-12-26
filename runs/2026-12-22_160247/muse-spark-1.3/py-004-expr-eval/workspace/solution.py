def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        _vars = {}
    else:
        _vars = variables
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")
    s = expr
    n = len(s)
    pos = 0

    def skip():
        nonlocal pos
        while pos < n and s[pos].isspace():
            pos += 1

    def parse_expr():
        nonlocal pos
        left = parse_term()
        while True:
            skip()
            if pos < n and (s[pos] == "+" or s[pos] == "-"):
                op = s[pos]
                pos += 1
                right = parse_term()
                if op == "+":
                    left = left + right
                else:
                    left = left - right
            else:
                break
        return left

    def parse_term():
        nonlocal pos
        left = parse_unary()
        while True:
            skip()
            if pos < n and (s[pos] == "*" or s[pos] == "/" or s[pos] == "%"):
                op = s[pos]
                pos += 1
                right = parse_unary()
                if op == "*":
                    left = left * right
                elif op == "/":
                    if right == 0:
                        raise ValueError("division by zero")
                    left = left / right
                else:
                    if right == 0:
                        raise ValueError("modulo by zero")
                    left = left % right
            else:
                break
        return left

    def parse_unary():
        nonlocal pos
        skip()
        if pos < n and s[pos] == "-":
            pos += 1
            return -parse_unary()
        if pos < n and s[pos] == "+":
            pos += 1
            return parse_unary()
        return parse_power()

    def parse_power():
        nonlocal pos
        base = parse_primary()
        skip()
        if pos < n and s[pos] == "^":
            pos += 1
            exp = parse_unary()
            try:
                r = base ** exp
            except ZeroDivisionError:
                raise ValueError("division by zero")
            except Exception:
                raise ValueError("invalid exponentiation")
            if isinstance(r, complex):
                raise ValueError("invalid exponentiation")
            return float(r)
        return base

    def parse_primary():
        nonlocal pos
        skip()
        if pos >= n:
            raise ValueError("unexpected end of expression")
        c = s[pos]
        if c == "(":
            pos += 1
            v = parse_expr()
            skip()
            if pos >= n or s[pos] != ")":
                raise ValueError("unbalanced parentheses")
            pos += 1
            return v
        if "0" <= c <= "9":
            start = pos
            while pos < n and "0" <= s[pos] <= "9":
                pos += 1
            if pos < n and s[pos] == ".":
                if pos + 1 < n and "0" <= s[pos + 1] <= "9":
                    pos += 1
                    while pos < n and "0" <= s[pos] <= "9":
                        pos += 1
                else:
                    pass
            text = s[start:pos]
            try:
                return float(text)
            except Exception:
                raise ValueError("invalid number")
        if ("A" <= c <= "Z") or ("a" <= c <= "z") or c == "_":
            start = pos
            pos += 1
            while pos < n and (("A" <= s[pos] <= "Z") or ("a" <= s[pos] <= "z") or ("0" <= s[pos] <= "9") or s[pos] == "_"):
                pos += 1
            name = s[start:pos]
            if name not in _vars:
                raise ValueError("unknown variable: " + name)
            try:
                return float(_vars[name])
            except ValueError:
                raise
            except Exception:
                raise ValueError("invalid variable value")
        raise ValueError("unexpected character")

    skip()
    if pos >= n:
        raise ValueError("empty expression")
    result = parse_expr()
    skip()
    if pos != n:
        raise ValueError("malformed expression")
    return float(result)
