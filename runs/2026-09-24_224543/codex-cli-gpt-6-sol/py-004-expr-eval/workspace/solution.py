def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    variables = {} if variables is None else variables
    values: list[float] = []
    operators: list[str] = []
    precedence = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "u-": 3, "^": 4}

    def apply_operator() -> None:
        op = operators.pop()
        if op == "u-":
            values.append(-values.pop())
            return

        right = values.pop()
        left = values.pop()
        if op == "+":
            result = left + right
        elif op == "-":
            result = left - right
        elif op == "*":
            result = left * right
        elif op == "/":
            if right == 0:
                raise ValueError("division by zero")
            result = left / right
        elif op == "%":
            if right == 0:
                raise ValueError("modulo by zero")
            result = left % right
        else:
            result = left ** right
            if isinstance(result, complex):
                raise ValueError("expression has a non-real result")
        values.append(float(result))

    i = 0
    expecting_operand = True

    while i < len(expr):
        char = expr[i]

        if char.isspace():
            i += 1
            continue

        if char.isascii() and char.isdigit():
            if not expecting_operand:
                raise ValueError("missing operator")
            start = i
            while i < len(expr) and expr[i].isascii() and expr[i].isdigit():
                i += 1
            if i < len(expr) and expr[i] == ".":
                i += 1
                while i < len(expr) and expr[i].isascii() and expr[i].isdigit():
                    i += 1
            values.append(float(expr[start:i]))
            expecting_operand = False
            continue

        if char.isascii() and (char.isalpha() or char == "_"):
            if not expecting_operand:
                raise ValueError("missing operator")
            start = i
            i += 1
            while i < len(expr) and expr[i].isascii() and (
                expr[i].isalnum() or expr[i] == "_"
            ):
                i += 1
            name = expr[start:i]
            if name not in variables:
                raise ValueError(f"unknown variable: {name}")
            values.append(float(variables[name]))
            expecting_operand = False
            continue

        if char == "(":
            if not expecting_operand:
                raise ValueError("missing operator")
            operators.append(char)
            i += 1
            continue

        if char == ")":
            if expecting_operand:
                raise ValueError("unexpected closing parenthesis")
            while operators and operators[-1] != "(":
                apply_operator()
            if not operators:
                raise ValueError("unbalanced parentheses")
            operators.pop()
            expecting_operand = False
            i += 1
            continue

        if char in "+-*/%^":
            if expecting_operand:
                if char != "-":
                    raise ValueError("expected an operand")
                operators.append("u-")
            else:
                while operators and operators[-1] != "(" and (
                    precedence[operators[-1]] > precedence[char]
                    or (
                        precedence[operators[-1]] == precedence[char]
                        and char != "^"
                    )
                ):
                    apply_operator()
                operators.append(char)
                expecting_operand = True
            i += 1
            continue

        raise ValueError(f"invalid character: {char}")

    if expecting_operand:
        raise ValueError("incomplete expression")

    while operators:
        if operators[-1] == "(":
            raise ValueError("unbalanced parentheses")
        apply_operator()

    return float(values[0])
