def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}

    values = []
    operators = []
    precedence = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "neg": 3, "^": 4}

    def apply_operator():
        op = operators.pop()

        if op == "neg":
            if not values:
                raise ValueError("Missing operand")
            values.append(-values.pop())
            return

        if len(values) < 2:
            raise ValueError("Missing operand")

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
                raise ValueError("Division by zero")
            result = left / right
        elif op == "%":
            if right == 0:
                raise ValueError("Modulo by zero")
            result = left % right
        elif op == "^":
            try:
                result = left ** right
            except (ZeroDivisionError, OverflowError) as error:
                raise ValueError("Invalid exponentiation") from error
            if isinstance(result, complex):
                raise ValueError("Non-real result")
        else:
            raise ValueError("Invalid operator")

        values.append(result)

    def is_letter(c):
        return "a" <= c <= "z" or "A" <= c <= "Z" or c == "_"

    def is_digit(c):
        return "0" <= c <= "9"

    i = 0
    n = len(expr)
    expect_operand = True

    while i < n:
        c = expr[i]

        if c.isspace():
            i += 1
            continue

        if expect_operand:
            if c == "-":
                operators.append("neg")
                i += 1
                continue

            if c == "(":
                operators.append("(")
                i += 1
                continue

            if is_digit(c):
                start = i
                while i < n and is_digit(expr[i]):
                    i += 1
                if i < n and expr[i] == ".":
                    i += 1
                    while i < n and is_digit(expr[i]):
                        i += 1
                values.append(float(expr[start:i]))
                expect_operand = False
                continue

            if is_letter(c):
                start = i
                i += 1
                while i < n and (is_letter(expr[i]) or is_digit(expr[i])):
                    i += 1
                name = expr[start:i]
                if name not in variables:
                    raise ValueError(f"Unknown variable: {name}")
                values.append(float(variables[name]))
                expect_operand = False
                continue

            raise ValueError(f"Expected operand at position {i}")

        if c == ")":
            while operators and operators[-1] != "(":
                apply_operator()
            if not operators:
                raise ValueError("Unbalanced parentheses")
            operators.pop()
            i += 1
            continue

        if c in "+-*/%^":
            while operators and operators[-1] != "(":
                top = operators[-1]
                if precedence[top] > precedence[c] or (
                    precedence[top] == precedence[c] and c != "^"
                ):
                    apply_operator()
                else:
                    break

            operators.append(c)
            expect_operand = True
            i += 1
            continue

        raise ValueError(f"Expected operator at position {i}")

    if expect_operand:
        raise ValueError("Incomplete expression")

    while operators:
        if operators[-1] == "(":
            raise ValueError("Unbalanced parentheses")
        apply_operator()

    if len(values) != 1:
        raise ValueError("Malformed expression")

    return float(values[0])
