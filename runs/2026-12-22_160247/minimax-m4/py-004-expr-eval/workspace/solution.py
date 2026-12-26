def evaluate(
    expr: str, variables: dict[str, float] | None = None
) -> float:
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")

    def is_ascii_digit(char: str) -> bool:
        return "0" <= char <= "9"

    def is_identifier_start(char: str) -> bool:
        return (
            char == "_"
            or "a" <= char <= "z"
            or "A" <= char <= "Z"
        )

    def is_identifier_part(char: str) -> bool:
        return is_identifier_start(char) or is_ascii_digit(char)

    # Tokenize the input.
    tokens: list[tuple[str, object]] = []
    index = 0
    length = len(expr)

    while index < length:
        char = expr[index]

        if char.isspace():
            index += 1
            continue

        if is_ascii_digit(char):
            start = index
            while index < length and is_ascii_digit(expr[index]):
                index += 1

            if index < length and expr[index] == ".":
                index += 1
                if index >= length or not is_ascii_digit(expr[index]):
                    raise ValueError("Malformed decimal number")
                while index < length and is_ascii_digit(expr[index]):
                    index += 1

            tokens.append(("number", float(expr[start:index])))
            continue

        if is_identifier_start(char):
            start = index
            index += 1
            while index < length and is_identifier_part(expr[index]):
                index += 1
            tokens.append(("identifier", expr[start:index]))
            continue

        if char in "+-*/%^":
            tokens.append(("operator", char))
        elif char == "(":
            tokens.append(("lparen", char))
        elif char == ")":
            tokens.append(("rparen", char))
        else:
            raise ValueError(f"Unexpected character: {char!r}")

        index += 1

    # Convert infix tokens to postfix notation using explicit stacks.
    precedence = {
        "+": 1,
        "-": 1,
        "*": 2,
        "/": 2,
        "%": 2,
        "unary-": 3,
        "^": 4,
    }
    output: list[tuple[str, object]] = []
    operators: list[str] = []
    expect_operand = True

    for kind, value in tokens:
        if kind in ("number", "identifier"):
            if not expect_operand:
                raise ValueError("Expected an operator")
            output.append((kind, value))
            expect_operand = False

        elif kind == "lparen":
            if not expect_operand:
                raise ValueError("Unexpected opening parenthesis")
            operators.append("(")
            expect_operand = True

        elif kind == "rparen":
            if expect_operand:
                raise ValueError("Expected an expression before ')'")

            while operators:
                operator = operators.pop()
                if operator == "(":
                    break
                output.append(("operator", operator))
            else:
                raise ValueError("Unbalanced parentheses")

            expect_operand = False

        else:
            if expect_operand:
                if value != "-":
                    raise ValueError("Expected an expression")
                operator = "unary-"
            else:
                operator = str(value)

            if operator != "unary-":
                current_precedence = precedence[operator]
                while operators and operators[-1] != "(":
                    top = operators[-1]
                    top_precedence = precedence[top]
                    if top_precedence > current_precedence or (
                        top_precedence == current_precedence and operator != "^"
                    ):
                        output.append(("operator", operators.pop()))
                    else:
                        break

            operators.append(operator)
            expect_operand = True

    if expect_operand:
        raise ValueError("Expected an expression")

    while operators:
        operator = operators.pop()
        if operator == "(":
            raise ValueError("Unbalanced parentheses")
        output.append(("operator", operator))

    # Evaluate the postfix expression.
    values: list[float] = []

    for kind, value in output:
        if kind == "number":
            values.append(float(value))

        elif kind == "identifier":
            name = str(value)
            if variables is None or name not in variables:
                raise ValueError(f"Unknown variable: {name!r}")
            try:
                variable_value = float(variables[name])
            except (TypeError, ValueError, OverflowError) as error:
                raise ValueError(
                    f"Variable {name!r} does not have a real numeric value"
                ) from error
            values.append(variable_value)

        else:
            operator = str(value)

            if operator == "unary-":
                if not values:
                    raise ValueError("Malformed expression")
                operand = values.pop()
                values.append(-operand)
                continue

            if len(values) < 2:
                raise ValueError("Malformed expression")

            right = values.pop()
            left = values.pop()

            if operator == "+":
                result = left + right
            elif operator == "-":
                result = left - right
            elif operator == "*":
                result = left * right
            elif operator == "/":
                if right == 0.0:
                    raise ValueError("Division by zero")
                result = left / right
            elif operator == "%":
                if right == 0.0:
                    raise ValueError("Modulo by zero")
                result = left % right
            elif operator == "^":
                try:
                    result = left ** right
                except (ZeroDivisionError, OverflowError) as error:
                    raise ValueError("Exponentiation is undefined") from error
                if not isinstance(result, float):
                    raise ValueError(
                        "Exponentiation produced a non-real result"
                    )
            else:
                raise ValueError(f"Unknown operator: {operator!r}")

            values.append(result)

    if len(values) != 1:
        raise ValueError("Malformed expression")

    return float(values[0])
