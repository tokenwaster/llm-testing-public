import math


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}

    values: list[float] = []
    operators: list[str] = []

    precedence = {
        "+": 1,
        "-": 1,
        "*": 2,
        "/": 2,
        "%": 2,
        "neg": 3,
        "^": 4,
    }

    def apply_operator() -> None:
        if not operators:
            raise ValueError("Missing operator")

        op = operators.pop()

        if op == "neg":
            if not values:
                raise ValueError("Missing operand")
            values[-1] = -values[-1]
            return

        if op == "(":
            raise ValueError("Unbalanced parentheses")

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
                result = math.pow(left, right)
            except (ValueError, OverflowError) as exc:
                raise ValueError("Invalid exponentiation") from exc
        else:
            raise ValueError("Unknown operator")

        values.append(result)

    def is_digit(ch: str) -> bool:
        return "0" <= ch <= "9"

    def is_name_start(ch: str) -> bool:
        return "a" <= ch <= "z" or "A" <= ch <= "Z" or ch == "_"

    i = 0
    n = len(expr)
    expect_operand = True

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if expect_operand:
            if ch == "-":
                # Prefix operators do not pop pending binary operators.
                # This permits both -2^2 and 2^-2.
                operators.append("neg")
                i += 1

            elif ch == "(":
                operators.append("(")
                i += 1

            elif is_digit(ch):
                start = i
                while i < n and is_digit(expr[i]):
                    i += 1

                if i < n and expr[i] == ".":
                    i += 1
                    if i >= n or not is_digit(expr[i]):
                        raise ValueError("Malformed decimal number")
                    while i < n and is_digit(expr[i]):
                        i += 1

                values.append(float(expr[start:i]))
                expect_operand = False

            elif is_name_start(ch):
                start = i
                i += 1
                while i < n and (is_name_start(expr[i]) or is_digit(expr[i])):
                    i += 1

                name = expr[start:i]
                if name not in variables:
                    raise ValueError(f"Unknown variable: {name}")

                values.append(float(variables[name]))
                expect_operand = False

            else:
                raise ValueError(f"Expected operand at position {i}")

        else:
            if ch in "+-*/%^":
                while operators and operators[-1] != "(":
                    top = operators[-1]

                    if precedence[top] > precedence[ch] or (
                        precedence[top] == precedence[ch] and ch != "^"
                    ):
                        apply_operator()
                    else:
                        break

                operators.append(ch)
                expect_operand = True
                i += 1

            elif ch == ")":
                while operators and operators[-1] != "(":
                    apply_operator()

                if not operators:
                    raise ValueError("Unbalanced parentheses")

                operators.pop()
                i += 1

            else:
                raise ValueError(f"Expected operator at position {i}")

    if expect_operand:
        raise ValueError("Empty expression or missing operand")

    while operators:
        apply_operator()

    if len(values) != 1:
        raise ValueError("Malformed expression")

    return float(values[0])
