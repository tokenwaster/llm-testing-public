def _is_ascii_digit(ch):
    return "0" <= ch <= "9"


def _is_ascii_alpha(ch):
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z")


def _is_ascii_alnum(ch):
    return _is_ascii_digit(ch) or _is_ascii_alpha(ch)


def _tokenize(expr):
    tokens = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if _is_ascii_digit(ch):
            j = i
            while j < n and _is_ascii_digit(expr[j]):
                j += 1

            if j < n and expr[j] == "." and j + 1 < n and _is_ascii_digit(expr[j + 1]):
                j += 1
                while j < n and _is_ascii_digit(expr[j]):
                    j += 1

            tokens.append(("num", expr[i:j]))
            i = j

        elif ch == "." and i + 1 < n and _is_ascii_digit(expr[i + 1]):
            j = i + 1
            while j < n and _is_ascii_digit(expr[j]):
                j += 1
            tokens.append(("num", expr[i:j]))
            i = j

        elif _is_ascii_alpha(ch) or ch == "_":
            j = i + 1
            while j < n and (_is_ascii_alnum(expr[j]) or expr[j] == "_"):
                j += 1
            tokens.append(("var", expr[i:j]))
            i = j

        elif ch == "+":
            tokens.append(("op", "+"))
            i += 1
        elif ch == "-":
            tokens.append(("op", "-"))
            i += 1
        elif ch == "*":
            tokens.append(("op", "*"))
            i += 1
        elif ch == "/":
            tokens.append(("op", "/"))
            i += 1
        elif ch == "%":
            tokens.append(("op", "%"))
            i += 1
        elif ch == "^":
            tokens.append(("op", "^"))
            i += 1
        elif ch == "(":
            tokens.append(("lpar", "("))
            i += 1
        elif ch == ")":
            tokens.append(("rpar", ")"))
            i += 1
        else:
            raise ValueError(f"invalid character in expression: {ch!r}")

    return tokens


def _float_from_number(text):
    try:
        return float(text)
    except OverflowError:
        return float("inf")
    except ValueError as exc:
        raise ValueError("invalid number") from exc


def _float_from_variable(value):
    try:
        return float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("variable value is not a float") from exc


def _power(base, exponent):
    if base == 0.0 and exponent < 0.0:
        raise ValueError("division by zero")

    if base < 0.0 and not exponent.is_integer():
        raise ValueError("negative base to a non-integer exponent is not a real number")

    try:
        result = base ** exponent
    except ZeroDivisionError:
        raise ValueError("division by zero")
    except OverflowError:
        if base < 0.0 and exponent.is_integer():
            numerator, _ = exponent.as_integer_ratio()
            return float("-inf") if (numerator & 1) else float("inf")
        return float("inf")
    except ValueError:
        raise ValueError("invalid power")

    if isinstance(result, complex):
        raise ValueError("negative base to a non-integer exponent is not a real number")

    return float(result)


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")

    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")

    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def advance():
        nonlocal pos
        token = tokens[pos]
        pos += 1
        return token

    def parse_primary():
        token = peek()
        if token is None:
            raise ValueError("unexpected end of expression")

        kind, value = token

        if kind == "num":
            advance()
            return _float_from_number(value)

        if kind == "var":
            advance()
            if variables is None:
                raise ValueError(f"unknown variable: {value}")
            try:
                var_value = variables[value]
            except (KeyError, TypeError) as exc:
                raise ValueError(f"unknown variable: {value}") from exc
            return _float_from_variable(var_value)

        if kind == "lpar":
            advance()
            value = parse_expression()
            closing = peek()
            if closing is None or closing[0] != "rpar":
                raise ValueError("missing closing parenthesis")
            advance()
            return value

        raise ValueError(f"unexpected token: {value!r}")

    def parse_power():
        base = parse_primary()
        token = peek()
        if token is not None and token[0] == "op" and token[1] == "^":
            advance()
            exponent = parse_unary()
            return _power(base, exponent)
        return base

    def parse_unary():
        token = peek()
        if token is not None and token[0] == "op" and token[1] == "-":
            advance()
            return -parse_unary()
        return parse_power()

    def parse_term():
        value = parse_unary()

        while True:
            token = peek()
            if token is None or token[0] != "op" or token[1] not in ("*", "/", "%"):
                break

            operator = token[1]
            advance()
            rhs = parse_unary()

            if operator == "*":
                value *= rhs
            elif operator == "/":
                if rhs == 0.0:
                    raise ValueError("division by zero")
                value /= rhs
            else:
                if rhs == 0.0:
                    raise ValueError("modulo by zero")
                value %= rhs

        return value

    def parse_expression():
        value = parse_term()

        while True:
            token = peek()
            if token is None or token[0] != "op" or token[1] not in ("+", "-"):
                break

            operator = token[1]
            advance()
            rhs = parse_term()

            if operator == "+":
                value += rhs
            else:
                value -= rhs

        return value

    result = parse_expression()

    if pos != len(tokens):
        raise ValueError("unexpected token at end of expression")

    return float(result)
