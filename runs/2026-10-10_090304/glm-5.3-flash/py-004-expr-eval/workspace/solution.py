def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    variables = variables or {}
    s = expr
    i = 0
    n = len(s)

    def skip_ws():
        nonlocal i
        while i < n and s[i].isspace():
            i += 1

    def peek():
        skip_ws()
        return s[i] if i < n else None

    def parse_number():
        nonlocal i
        start = i
        while i < n and (s[i].isdigit() or s[i] == '.'):
            i += 1
        text = s[start:i]
        if text.count('.') > 1:
            raise ValueError(f"malformed number: {text}")
        return float(text)

    def parse_identifier():
        nonlocal i
        start = i
        if not (s[i].isalpha() or s[i] == '_'):
            raise ValueError("malformed syntax")
        while i < n and (s[i].isalnum() or s[i] == '_'):
            i += 1
        return s[start:i]

    def parse_primary():
        c = peek()
        if c is None:
            raise ValueError("unexpected end of expression")
        if c == '(':
            nonlocal i
            i += 1
            v = parse_expr(0)
            if peek() != ')':
                raise ValueError("unbalanced parentheses")
            i += 1
            return v
        if c.isdigit() or c == '.':
            if c == '.':
                raise ValueError("malformed syntax")
            return parse_number()
        if c.isalpha() or c == '_':
            name = parse_identifier()
            if name not in variables:
                raise ValueError(f"unknown variable: {name}")
            return float(variables[name])
        raise ValueError("malformed syntax")

    def parse_pow():
        base = parse_primary()
        c = peek()
        if c == '^':
            nonlocal i
            i += 1
            # right-assoc; exponent may include unary minus
            return float(base) ** parse_unary()
        return base

    def parse_unary():
        c = peek()
        if c == '-':
            nonlocal i
            i += 1
            return -parse_unary()
        if c == '+':
            i += 1
            return parse_unary()
        return parse_pow()

    # precedence levels: %, * / (4), + - (3)
    LEVELS = [
        {'%'},
        {'*', '/'},
        {'+', '-'},
    ]

    def parse_expr(level):
        if level == 3:
            return parse_unary()
        left = parse_expr(level + 1)
        while True:
            c = peek()
            if c is None or c not in LEVELS[level]:
                break
            nonlocal i
            i += 1
            right = parse_expr(level + 1)
            if c == '+':
                left = left + right
            elif c == '-':
                left = left - right
            elif c == '*':
                left = left * right
            elif c == '/':
                if right == 0:
                    raise ValueError("division by zero")
                left = left / right
            else:
                if right == 0:
                    raise ValueError("modulo by zero")
                left = left % right
        return left

    result = parse_expr(0)
    skip_ws()
    if i != n:
        raise ValueError("malformed syntax")
    return float(result)
