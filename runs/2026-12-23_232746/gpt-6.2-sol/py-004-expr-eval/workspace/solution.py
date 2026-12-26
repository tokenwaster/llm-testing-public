from math import pow


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    precedence = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "neg": 3, "^": 4}
    values: list[float] = []
    operators: list[str] = []

    def reduce_operator() -> None:
        op = operators.pop()
        if op == "neg":
            values[-1] = -values[-1]
            return

        right = values.pop()
        left = values.pop()
        if op == "+":
            result = left + right
        elif op == "-":
            result = left - right
        elif op == "*":
            result = left * right
        elif op == "^":
            result = pow(left, right)
        else:
            if right == 0.0:
                raise ValueError("Division or modulo by zero")
            result = left / right if op == "/" else left % right
        values.append(result)

    def is_digit(char: str) -> bool:
        return "0" <= char <= "9"

    def is_name_start(char: str) -> bool:
        return char == "_" or "a" <= char <= "z" or "A" <= char <= "Z"

    i = 0
    n = len(expr)
    expect_operand = True

    while i < n:
        char = expr[i]
        if char.isspace():
            i += 1
            continue

        if expect_operand:
            if char == "-":
                # A prefix operator cannot reduce a pending binary operator.
                operators.append("neg")
                i += 1
                continue
            if char == "(":
                operators.append(char)
                i += 1
                continue

            start = i
            if is_digit(char):
                while i < n and is_digit(expr[i]):
                    i += 1
                if i < n and expr[i] == ".":
                    i += 1
                    fraction_start = i
                    while i < n and is_digit(expr[i]):
                        i += 1
                    if i == fraction_start:
                        raise ValueError("Expected a digit after the decimal point")
                values.append(float(expr[start:i]))
            elif is_name_start(char):
                i += 1
                while i < n and (is_name_start(expr[i]) or is_digit(expr[i])):
                    i += 1
                name = expr[start:i]
                if variables is None or name not in variables:
                    raise ValueError(f"Unknown variable: {name}")
                values.append(float(variables[name]))
            else:
                raise ValueError(f"Expected an operand at position {i}")

            expect_operand = False
            continue

        if char == ")":
            while operators and operators[-1] != "(":
                reduce_operator()
            if not operators:
                raise ValueError("Unmatched closing parenthesis")
            operators.pop()
        elif char in precedence:
            while operators and operators[-1] != "(":
                top = operators[-1]
                if precedence[top] < precedence[char]:
                    break
                if precedence[top] == precedence[char] and char == "^":
                    break
                reduce_operator()
            operators.append(char)
            expect_operand = True
        else:
            raise ValueError(f"Expected an operator at position {i}")
        i += 1

    if expect_operand:
        raise ValueError("Expected an operand")
    if "(" in operators:
        raise ValueError("Unmatched opening parenthesis")
    while operators:
        reduce_operator()
    return values[0]
