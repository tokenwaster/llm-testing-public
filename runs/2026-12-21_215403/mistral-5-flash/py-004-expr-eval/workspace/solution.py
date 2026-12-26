def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    tokens = []
    i = 0
    n = len(expr)

    def is_digit(ch: str) -> bool:
        return "0" <= ch <= "9"

    def is_name_start(ch: str) -> bool:
        return ch == "_" or "a" <= ch <= "z" or "A" <= ch <= "Z"

    def is_name_part(ch: str) -> bool:
        return is_name_start(ch) or is_digit(ch)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if is_digit(ch):
            start = i
            while i < n and is_digit(expr[i]):
                i += 1

            if i < n and expr[i] == ".":
                i += 1
                fraction_start = i
                while i < n and is_digit(expr[i]):
                    i += 1
                if i == fraction_start:
                    raise ValueError("malformed number")

            tokens.append(("number", float(expr[start:i])))
            continue

        if is_name_start(ch):
            start = i
            i += 1
            while i < n and is_name_part(expr[i]):
                i += 1
            tokens.append(("name", expr[start:i]))
            continue

        if ch in "+-*/%^()":
            tokens.append((ch, ch))
            i += 1
            continue

        raise ValueError(f"unexpected character: {ch!r}")

    tokens.append(("eof", None))
    position = 0
    scope = {} if variables is None else variables

    def peek() -> str:
        return tokens[position][0]

    def parse_primary() -> float:
        nonlocal position

        kind, value = tokens[position]

        if kind == "number":
            position += 1
            return float(value)

        if kind == "name":
            position += 1
            if value not in scope:
                raise ValueError(f"unknown variable: {value}")
            return float(scope[value])

        if kind == "(":
            position += 1
            result = parse_expression()
            if peek() != ")":
                raise ValueError("unbalanced parentheses")
            position += 1
            return result

        raise ValueError("expected a number, variable, or parenthesized expression")

    def parse_power() -> float:
        nonlocal position

        base = parse_primary()
        if peek() != "^":
            return base

        position += 1
        exponent = parse_unary()

        try:
            result = base ** exponent
        except ZeroDivisionError as exc:
            raise ValueError("division by zero") from exc
        except OverflowError as exc:
            raise ValueError("numerical result out of range") from exc

        if isinstance(result, complex):
            raise ValueError("expression did not evaluate to a real number")
        return float(result)

    def parse_unary() -> float:
        nonlocal position

        if peek() == "-":
            position += 1
            return -parse_unary()
        return parse_power()

    def parse_term() -> float:
        nonlocal position

        result = parse_unary()

        while peek() in ("*", "/", "%"):
            operator = peek()
            position += 1
            right = parse_unary()

            if operator == "*":
                result *= right
            elif operator == "/":
                if right == 0.0:
                    raise ValueError("division by zero")
                result /= right
            else:
                if right == 0.0:
                    raise ValueError("modulo by zero")
                result %= right

        return result

    def parse_expression() -> float:
        nonlocal position

        result = parse_term()

        while peek() in ("+", "-"):
            operator = peek()
            position += 1
            right = parse_term()

            if operator == "+":
                result += right
            else:
                result -= right

        return result

    result = parse_expression()
    if peek() != "eof":
        raise ValueError("unexpected token")

    return float(result)
