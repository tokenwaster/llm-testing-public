from math import pow


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    precedence = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "neg": 3, "^": 4}
    values: list[float] = []
    operators: list[str] = []
    expecting_operand = True

    def apply_operator() -> None:
        operator = operators.pop()
        right = values.pop()
        if operator == "neg":
            values.append(-right)
            return

        left = values.pop()
        if operator == "+":
            result = left + right
        elif operator == "-":
            result = left - right
        elif operator == "*":
            result = left * right
        elif operator in ("/", "%"):
            if right == 0.0:
                raise ValueError("division or modulo by zero")
            result = left / right if operator == "/" else left % right
        else:
            result = pow(left, right)
        values.append(result)

    index = 0
    while index < len(expr):
        char = expr[index]
        if char.isspace():
            index += 1
            continue

        if expecting_operand:
            if char == "-":
                operators.append("neg")
                index += 1
            elif char == "(":
                operators.append(char)
                index += 1
            elif "0" <= char <= "9":
                start = index
                while index < len(expr) and "0" <= expr[index] <= "9":
                    index += 1
                if index < len(expr) and expr[index] == ".":
                    index += 1
                    fractional_start = index
                    while index < len(expr) and "0" <= expr[index] <= "9":
                        index += 1
                    if index == fractional_start:
                        raise ValueError("expected digits after decimal point")
                values.append(float(expr[start:index]))
                expecting_operand = False
            elif char == "_" or (char.isascii() and char.isalpha()):
                start = index
                index += 1
                while index < len(expr):
                    char = expr[index]
                    if char != "_" and not (char.isascii() and char.isalnum()):
                        break
                    index += 1
                name = expr[start:index]
                if variables is None or name not in variables:
                    raise ValueError(f"unknown variable: {name}")
                values.append(float(variables[name]))
                expecting_operand = False
            else:
                raise ValueError(f"expected an operand at position {index}")
            continue

        if char == ")":
            while operators and operators[-1] != "(":
                apply_operator()
            if not operators:
                raise ValueError("unmatched closing parenthesis")
            operators.pop()
        elif char in precedence:
            while operators and operators[-1] != "(":
                previous = precedence[operators[-1]]
                current = precedence[char]
                if previous < current or (previous == current and char == "^"):
                    break
                apply_operator()
            operators.append(char)
            expecting_operand = True
        else:
            raise ValueError(f"expected an operator at position {index}")
        index += 1

    if expecting_operand:
        raise ValueError("expected an operand at end of expression")
    while operators:
        if operators[-1] == "(":
            raise ValueError("unmatched opening parenthesis")
        apply_operator()
    return values[0]
