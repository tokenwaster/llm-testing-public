def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")

    env = {} if variables is None else variables
    tokens: list[tuple[str, object]] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if "0" <= ch <= "9":
            start = i
            while i < n and "0" <= expr[i] <= "9":
                i += 1
            if i < n and expr[i] == ".":
                i += 1
                if i >= n or not ("0" <= expr[i] <= "9"):
                    raise ValueError("invalid number")
                while i < n and "0" <= expr[i] <= "9":
                    i += 1
            try:
                tokens.append(("NUM", float(expr[start:i])))
            except OverflowError:
                tokens.append(("NUM", float("inf")))
            continue

        if ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_":
            start = i
            i += 1
            while i < n:
                c = expr[i]
                if (
                    ("a" <= c <= "z")
                    or ("A" <= c <= "Z")
                    or ("0" <= c <= "9")
                    or c == "_"
                ):
                    i += 1
                else:
                    break
            tokens.append(("VAR", expr[start:i]))
            continue

        if ch in "+-*/%^()":
            if ch == "(":
                tokens.append(("LPAREN", "("))
            elif ch == ")":
                tokens.append(("RPAREN", ")"))
            else:
                tokens.append(("OP", ch))
            i += 1
            continue

        raise ValueError(f"invalid character: {ch!r}")

    precedence = {
        "+": 1,
        "-": 1,
        "*": 2,
        "/": 2,
        "%": 2,
        "u-": 3,
        "^": 4,
    }

    values: list[float] = []
    ops: list[str] = []

    def apply_operator(op: str) -> None:
        if op == "u-":
            if not values:
                raise ValueError("malformed expression")
            values[-1] = -values[-1]
            return

        if len(values) < 2:
            raise ValueError("malformed expression")

        right = values.pop()
        left = values.pop()

        if op == "+":
            values.append(left + right)
        elif op == "-":
            values.append(left - right)
        elif op == "*":
            values.append(left * right)
        elif op == "/":
            if right == 0:
                raise ValueError("division by zero")
            values.append(left / right)
        elif op == "%":
            if right == 0:
                raise ValueError("modulo by zero")
            values.append(left % right)
        elif op == "^":
            try:
                result = left ** right
            except ZeroDivisionError:
                raise ValueError("division by zero") from None
            except OverflowError:
                if left > 0:
                    values.append(float("inf"))
                elif left < 0:
                    odd_integer = (
                        right.is_integer()
                        and abs(right) < 2**53
                        and int(right) % 2 != 0
                    )
                    values.append(float("-inf") if odd_integer else float("inf"))
                else:
                    values.append(float("inf"))
                return

            if isinstance(result, complex):
                raise ValueError("exponentiation result is not real")
            values.append(float(result))
        else:
            raise ValueError("unknown operator")

    expect_value = True

    for kind, value in tokens:
        if expect_value:
            if kind == "NUM":
                values.append(float(value))
                expect_value = False
            elif kind == "VAR":
                if value not in env:
                    raise ValueError(f"unknown variable: {value}")
                try:
                    values.append(float(env[value]))
                except (TypeError, ValueError):
                    raise ValueError(f"invalid value for variable: {value}") from None
                expect_value = False
            elif kind == "LPAREN":
                ops.append("(")
            elif kind == "OP" and value == "-":
                ops.append("u-")
            else:
                raise ValueError("malformed expression")
        else:
            if kind == "OP":
                op = value
                while ops and ops[-1] != "(":
                    top = ops[-1]
                    if op == "^":
                        should_pop = precedence[top] > precedence[op]
                    else:
                        should_pop = precedence[top] >= precedence[op]
                    if not should_pop:
                        break
                    apply_operator(ops.pop())
                ops.append(op)
                expect_value = True
            elif kind == "RPAREN":
                while ops and ops[-1] != "(":
                    apply_operator(ops.pop())
                if not ops:
                    raise ValueError("unbalanced parentheses")
                ops.pop()
            else:
                raise ValueError("malformed expression")

    if expect_value:
        raise ValueError("malformed expression")

    while ops:
        op = ops.pop()
        if op == "(":
            raise ValueError("unbalanced parentheses")
        apply_operator(op)

    if len(values) != 1:
        raise ValueError("malformed expression")

    return float(values[0])
