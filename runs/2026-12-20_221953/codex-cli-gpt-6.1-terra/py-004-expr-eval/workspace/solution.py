def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    variables = {} if variables is None else variables
    pos = 0
    length = len(expr)

    def skip_whitespace():
        nonlocal pos
        while pos < length and expr[pos].isspace():
            pos += 1

    def consume(char):
        nonlocal pos
        skip_whitespace()
        if pos < length and expr[pos] == char:
            pos += 1
            return True
        return False

    def parse_expression():
        value = parse_term()
        while True:
            if consume("+"):
                value += parse_term()
            elif consume("-"):
                value -= parse_term()
            else:
                return value

    def parse_term():
        value = parse_unary()
        while True:
            if consume("*"):
                value *= parse_unary()
            elif consume("/"):
                divisor = parse_unary()
                if divisor == 0:
                    raise ValueError("division by zero")
                value /= divisor
            elif consume("%"):
                divisor = parse_unary()
                if divisor == 0:
                    raise ValueError("modulo by zero")
                value %= divisor
            else:
                return value

    def parse_unary():
        if consume("-"):
            return -parse_unary()
        return parse_power()

    def parse_power():
        value = parse_primary()
        if consume("^"):
            value = value ** parse_unary()
        return value

    def parse_primary():
        nonlocal pos
        skip_whitespace()
        if pos >= length:
            raise ValueError("expected an operand")

        if consume("("):
            value = parse_expression()
            if not consume(")"):
                raise ValueError("unbalanced parentheses")
            return value

        char = expr[pos]
        if "0" <= char <= "9":
            start = pos
            while pos < length and "0" <= expr[pos] <= "9":
                pos += 1
            if pos < length and expr[pos] == ".":
                pos += 1
                if pos >= length or not ("0" <= expr[pos] <= "9"):
                    raise ValueError("invalid number")
                while pos < length and "0" <= expr[pos] <= "9":
                    pos += 1
            return float(expr[start:pos])

        if ("a" <= char <= "z") or ("A" <= char <= "Z") or char == "_":
            start = pos
            pos += 1
            while pos < length:
                char = expr[pos]
                if (
                    ("a" <= char <= "z")
                    or ("A" <= char <= "Z")
                    or ("0" <= char <= "9")
                    or char == "_"
                ):
                    pos += 1
                else:
                    break
            name = expr[start:pos]
            if name not in variables:
                raise ValueError(f"unknown variable: {name}")
            return float(variables[name])

        raise ValueError("expected an operand")

    try:
        result = parse_expression()
        skip_whitespace()
        if pos != length:
            raise ValueError("unexpected token")
        return float(result)
    except ZeroDivisionError as exc:
        raise ValueError("division by zero") from exc
