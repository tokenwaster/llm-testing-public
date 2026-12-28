def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    tokens = []
    i = 0
    n = len(expr)

    def is_digit(ch):
        return "0" <= ch <= "9"

    def is_name_start(ch):
        return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_"

    def is_name_char(ch):
        return is_name_start(ch) or is_digit(ch)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch in "+-*/%^":
            tokens.append(("OP", ch))
            i += 1
            continue

        if ch == "(":
            tokens.append(("LPAREN", ch))
            i += 1
            continue

        if ch == ")":
            tokens.append(("RPAREN", ch))
            i += 1
            continue

        if is_digit(ch) or (
            ch == "." and i + 1 < n and is_digit(expr[i + 1])
        ):
            start = i
            while i < n and is_digit(expr[i]):
                i += 1
            if i < n and expr[i] == ".":
                i += 1
                while i < n and is_digit(expr[i]):
                    i += 1
            tokens.append(("NUMBER", float(expr[start:i])))
            continue

        if is_name_start(ch):
            start = i
            i += 1
            while i < n and is_name_char(expr[i]):
                i += 1
            tokens.append(("NAME", expr[start:i]))
            continue

        raise ValueError(f"Invalid character in expression: {ch!r}")

    tokens.append(("END", None))
    pos = 0

    def peek():
        return tokens[pos]

    def accept(kind, value=None):
        nonlocal pos
        token = tokens[pos]
        if token[0] == kind and (value is None or token[1] == value):
            pos += 1
            return True
        return False

    def parse_expression():
        value = parse_term()
        while True:
            if accept("OP", "+"):
                value += parse_term()
            elif accept("OP", "-"):
                value -= parse_term()
            else:
                return value

    def parse_term():
        value = parse_unary()
        while True:
            if accept("OP", "*"):
                value *= parse_unary()
            elif accept("OP", "/"):
                divisor = parse_unary()
                if divisor == 0:
                    raise ValueError("Division by zero")
                value /= divisor
            elif accept("OP", "%"):
                divisor = parse_unary()
                if divisor == 0:
                    raise ValueError("Modulo by zero")
                value %= divisor
            else:
                return value

    def parse_unary():
        if accept("OP", "-"):
            return -parse_unary()
        return parse_power()

    def parse_power():
        base = parse_primary()
        if accept("OP", "^"):
            exponent = parse_unary()
            try:
                value = base ** exponent
            except ZeroDivisionError as exc:
                raise ValueError("Division by zero") from exc
            except (OverflowError, ValueError) as exc:
                raise ValueError("Invalid exponentiation") from exc
            if isinstance(value, complex):
                raise ValueError("Complex result is not supported")
            return float(value)
        return base

    def parse_primary():
        kind, value = peek()

        if kind == "NUMBER":
            pos_advance()
            return value

        if kind == "NAME":
            pos_advance()
            if variables is None or value not in variables:
                raise ValueError(f"Unknown variable: {value}")
            try:
                return float(variables[value])
            except (TypeError, ValueError, OverflowError) as exc:
                raise ValueError(f"Invalid value for variable: {value}") from exc

        if kind == "LPAREN":
            pos_advance()
            result = parse_expression()
            if not accept("RPAREN"):
                raise ValueError("Unbalanced parentheses")
            return result

        raise ValueError("Malformed syntax")

    def pos_advance():
        nonlocal pos
        pos += 1

    result = parse_expression()
    if not accept("END"):
        raise ValueError("Malformed syntax or trailing tokens")
    return float(result)
