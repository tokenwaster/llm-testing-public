def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    values: list[float] = []
    operators: list[str] = []
    precedence = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "neg": 3, "^": 4}

    def apply_operator() -> None:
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
        elif op == "/":
            if right == 0:
                raise ValueError("division by zero")
            result = left / right
        elif op == "%":
            if right == 0:
                raise ValueError("modulo by zero")
            result = left % right
        else:
            from math import pow

            try:
                result = pow(left, right)
            except OverflowError as error:
                raise ValueError("exponentiation overflow") from error
        values.append(result)

    i = 0
    need_operand = True
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
            continue

        if need_operand:
            if c == "-":
                operators.append("neg")
            elif c == "(":
                operators.append("(")
            elif "0" <= c <= "9":
                start = i
                while i < len(expr) and "0" <= expr[i] <= "9":
                    i += 1
                if i < len(expr) and expr[i] == ".":
                    i += 1
                    while i < len(expr) and "0" <= expr[i] <= "9":
                        i += 1
                values.append(float(expr[start:i]))
                need_operand = False
                continue
            elif c == "_" or (c.isascii() and c.isalpha()):
                start = i
                i += 1
                while i < len(expr):
                    char = expr[i]
                    if char != "_" and not (char.isascii() and char.isalnum()):
                        break
                    i += 1
                name = expr[start:i]
                if variables is None or name not in variables:
                    raise ValueError(f"unknown variable: {name}")
                values.append(float(variables[name]))
                need_operand = False
                continue
            else:
                raise ValueError(f"expected an operand at position {i}")
        elif c == ")":
            while operators and operators[-1] != "(":
                apply_operator()
            if not operators:
                raise ValueError("unmatched closing parenthesis")
            operators.pop()
        elif c in "+-*/%^":
            while operators and operators[-1] != "(":
                top = precedence[operators[-1]]
                if top < precedence[c] or (top == precedence[c] and c == "^"):
                    break
                apply_operator()
            operators.append(c)
            need_operand = True
        else:
            raise ValueError(f"expected an operator at position {i}")
        i += 1

    if need_operand:
        raise ValueError("expected an operand")
    while operators:
        if operators[-1] == "(":
            raise ValueError("unmatched opening parenthesis")
        apply_operator()
    return values[0]
