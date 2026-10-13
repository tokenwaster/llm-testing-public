def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    variables = variables or {}
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")

    tokens = []
    i, n = 0, len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
        elif c.isdigit() or (c == "." and i + 1 < n and expr[i + 1].isdigit()):
            j = i
            while j < n and expr[j] in "0123456789":
                j += 1
            if j < n and expr[j] == ".":
                j += 1
                while j < n and expr[j] in "0123456789":
                    j += 1
            tokens.append(("num", float(expr[i:j])))
            i = j
        elif c.isascii() and (c.isalpha() or c == "_"):
            j = i
            while j < n and expr[j].isascii() and (expr[j].isalnum() or expr[j] == "_"):
                j += 1
            tokens.append(("var", expr[i:j]))
            i = j
        elif c in "+-*/%^()":
            tokens.append(("op", c))
            i += 1
        else:
            raise ValueError(f"unexpected character {c!r}")

    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def is_op(tok, *ops):
        return tok is not None and tok[0] == "op" and tok[1] in ops

    def parse_expr():
        nonlocal pos
        left = parse_term()
        while is_op(peek(), "+", "-"):
            op = tokens[pos][1]
            pos += 1
            right = parse_term()
            left = left + right if op == "+" else left - right
        return left

    def parse_term():
        nonlocal pos
        left = parse_unary()
        while is_op(peek(), "*", "/", "%"):
            op = tokens[pos][1]
            pos += 1
            right = parse_unary()
            if op == "*":
                left = left * right
            else:
                if right == 0:
                    raise ValueError("division by zero")
                left = left / right if op == "/" else left % right
        return left

    def parse_unary():
        nonlocal pos
        if is_op(peek(), "-"):
            pos += 1
            return -parse_unary()
        return parse_power()

    def parse_power():
        nonlocal pos
        base = parse_atom()
        if is_op(peek(), "^"):
            pos += 1
            exp = parse_unary()  # right-associative, allows unary minus in exponent
            try:
                res = base ** exp
            except ZeroDivisionError:
                raise ValueError("division by zero")
            except OverflowError:
                raise ValueError("overflow")
            if isinstance(res, complex):
                raise ValueError("complex result")
            return float(res)
        return base

    def parse_atom():
        nonlocal pos
        tok = peek()
        if tok is None:
            raise ValueError("unexpected end of expression")
        pos += 1
        if tok[0] == "num":
            return tok[1]
        if tok[0] == "var":
            if tok[1] not in variables:
                raise ValueError(f"unknown variable {tok[1]!r}")
            return float(variables[tok[1]])
        if tok[1] == "(":
            val = parse_expr()
            if not is_op(peek(), ")"):
                raise ValueError("unbalanced parentheses")
            pos += 1
            return val
        raise ValueError(f"unexpected token {tok[1]!r}")

    result = parse_expr()
    if pos != len(tokens):
        raise ValueError("unexpected trailing tokens")
    return float(result)
