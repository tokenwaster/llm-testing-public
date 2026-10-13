def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}

    tokens = []
    i = 0

    while i < len(expr):
        char = expr[i]

        if char.isspace():
            i += 1
        elif char.isdigit():
            start = i
            while i < len(expr) and expr[i].isdigit():
                i += 1

            if i < len(expr) and expr[i] == ".":
                i += 1
                decimal_start = i
                while i < len(expr) and expr[i].isdigit():
                    i += 1
                if i == decimal_start:
                    raise ValueError("Malformed number")

            tokens.append(("number", float(expr[start:i])))
        elif char.isalpha() or char == "_":
            start = i
            i += 1
            while i < len(expr) and (expr[i].isalnum() or expr[i] == "_"):
                i += 1
            tokens.append(("name", expr[start:i]))
        elif char in "+-*/%^()":
            tokens.append((char, char))
            i += 1
        else:
            raise ValueError(f"Unexpected character: {char}")

    tokens.append(("end", None))
    position = 0

    def peek():
        return tokens[position][0]

    def consume(kind):
        nonlocal position
        if peek() != kind:
            raise ValueError("Malformed syntax")
        token = tokens[position][1]
        position += 1
        return token

    def parse_atom():
        if peek() == "number":
            return consume("number")
        if peek() == "name":
            name = consume("name")
            if name not in variables:
                raise ValueError(f"Unknown variable: {name}")
            return float(variables[name])
        if peek() == "(":
            consume("(")
            value = parse_expression()
            consume(")")
            return value
        raise ValueError("Malformed syntax")

    def parse_power():
        value = parse_atom()
        if peek() == "^":
            consume("^")
            value = value ** parse_unary()
        return value

    def parse_unary():
        if peek() == "-":
            consume("-")
            return -parse_unary()
        return parse_power()

    def parse_term():
        value = parse_unary()
        while peek() in ("*", "/", "%"):
            operator = tokens[position][0]
            consume(operator)
            right = parse_unary()
            if operator == "*":
                value *= right
            elif operator == "/":
                if right == 0:
                    raise ValueError("Division by zero")
                value /= right
            else:
                if right == 0:
                    raise ValueError("Modulo by zero")
                value %= right
        return value

    def parse_expression():
        value = parse_term()
        while peek() in ("+", "-"):
            operator = tokens[position][0]
            consume(operator)
            right = parse_term()
            if operator == "+":
                value += right
            else:
                value -= right
        return value

    result = parse_expression()
    if peek() != "end":
        raise ValueError("Malformed syntax")
    return float(result)
