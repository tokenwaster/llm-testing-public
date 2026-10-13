def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")

    variables = {} if variables is None else variables
    values = []
    operators = []
    precedence = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "neg": 3, "^": 4}

    def apply_operator():
        op = operators.pop()
        if op == "neg":
            if not values:
                raise ValueError("Missing operand")
            values[-1] = -values[-1]
            return

        if len(values) < 2:
            raise ValueError("Missing operand")

        right = values.pop()
        left = values.pop()
        if op in ("/", "%") and right == 0:
            raise ValueError("Division or modulo by zero")

        try:
            if op == "+":
                result = left + right
            elif op == "-":
                result = left - right
            elif op == "*":
                result = left * right
            elif op == "/":
                result = left / right
            elif op == "%":
                result = left % right
            else:
                result = left ** right
            values.append(float(result))
        except (ArithmeticError, TypeError, ValueError) as error:
            raise ValueError("Invalid arithmetic operation") from error

    def is_name_start(char):
        return "a" <= char <= "z" or "A" <= char <= "Z" or char == "_"

    def is_digit(char):
        return "0" <= char <= "9"

    i = 0
    expecting_operand = True

    while i < len(expr):
        char = expr[i]

        if char.isspace():
            i += 1
            continue

        if is_digit(char):
            if not expecting_operand:
                raise ValueError("Missing operator")
            start = i
            while i < len(expr) and is_digit(expr[i]):
                i += 1
            if i < len(expr) and expr[i] == ".":
                i += 1
                while i < len(expr) and is_digit(expr[i]):
                    i += 1
            values.append(float(expr[start:i]))
            expecting_operand = False
            continue

        if is_name_start(char):
            if not expecting_operand:
                raise ValueError("Missing operator")
            start = i
            i += 1
            while i < len(expr) and (
                is_name_start(expr[i]) or is_digit(expr[i])
            ):
                i += 1
            name = expr[start:i]
            if name not in variables:
                raise ValueError(f"Unknown variable: {name}")
            try:
                values.append(float(variables[name]))
            except (TypeError, ValueError, OverflowError) as error:
                raise ValueError(f"Invalid value for variable: {name}") from error
            expecting_operand = False
            continue

        if char == "(":
            if not expecting_operand:
                raise ValueError("Missing operator")
            operators.append("(")

        elif char == ")":
            if expecting_operand:
                raise ValueError("Missing operand or unmatched parenthesis")
            while operators and operators[-1] != "(":
                apply_operator()
            if not operators:
                raise ValueError("Unmatched closing parenthesis")
            operators.pop()

        elif char in "+-*/%^":
            if expecting_operand:
                if char != "-":
                    raise ValueError("Missing operand")
                # Prefix operators do not pop pending binary operators.
                operators.append("neg")
            else:
                while operators and operators[-1] != "(":
                    top = operators[-1]
                    if precedence[top] < precedence[char]:
                        break
                    if precedence[top] == precedence[char] and char == "^":
                        break
                    apply_operator()
                operators.append(char)
                expecting_operand = True

        else:
            raise ValueError(f"Unexpected character: {char!r}")

        i += 1

    if expecting_operand:
        raise ValueError("Empty expression or missing operand")

    while operators:
        if operators[-1] == "(":
            raise ValueError("Unmatched opening parenthesis")
        apply_operator()

    if len(values) != 1:
        raise ValueError("Malformed expression")
    return float(values[0])
