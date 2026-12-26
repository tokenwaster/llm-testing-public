def _pow(base: float, exponent: float) -> float:
    if base == 0.0 and exponent < 0.0:
        raise ValueError("division by zero")
    if base < 0.0 and not exponent.is_integer():
        raise ValueError("negative base with non-integer exponent")
    try:
        return float(base ** exponent)
    except ZeroDivisionError:
        raise ValueError("division by zero") from None
    except OverflowError:
        if base < 0.0 and exponent.is_integer() and int(exponent) % 2:
            return float("-inf")
        return float("inf")


def _tokenize(expr: str, variables: dict[str, float]) -> list[tuple[str, object]]:
    tokens: list[tuple[str, object]] = []
    i = 0
    n = len(expr)
    prev: str | None = None

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if "0" <= ch <= "9":
            start = i
            i += 1
            while i < n and "0" <= expr[i] <= "9":
                i += 1
            if i < n and expr[i] == ".":
                i += 1
                while i < n and "0" <= expr[i] <= "9":
                    i += 1
            tokens.append(("num", float(expr[start:i])))
            prev = "num"
            continue

        if ch == "." and i + 1 < n and "0" <= expr[i + 1] <= "9":
            start = i
            i += 1
            while i < n and "0" <= expr[i] <= "9":
                i += 1
            tokens.append(("num", float(expr[start:i])))
            prev = "num"
            continue

        if ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_":
            start = i
            i += 1
            while (
                i < n
                and (
                    ("a" <= expr[i] <= "z")
                    or ("A" <= expr[i] <= "Z")
                    or ("0" <= expr[i] <= "9")
                    or expr[i] == "_"
                )
            ):
                i += 1
            name = expr[start:i]
            if name not in variables:
                raise ValueError(f"unknown variable: {name}")
            try:
                value = float(variables[name])
            except (TypeError, ValueError):
                raise ValueError(f"invalid value for variable: {name}") from None
            tokens.append(("num", value))
            prev = "num"
            continue

        if ch == "(":
            tokens.append(("lparen", None))
            prev = "lparen"
            i += 1
            continue

        if ch == ")":
            tokens.append(("rparen", None))
            prev = "rparen"
            i += 1
            continue

        if ch in "+*/%^":
            tokens.append(("op", ch))
            prev = "op"
            i += 1
            continue

        if ch == "-":
            if prev is None or prev in ("op", "unary", "lparen"):
                tokens.append(("unary", "-"))
                prev = "unary"
            else:
                tokens.append(("op", "-"))
                prev = "op"
            i += 1
            continue

        raise ValueError(f"invalid character: {ch}")

    return tokens


def _precedence(token: tuple[str, object]) -> int:
    kind, value = token
    if kind == "unary":
        return 3
    if kind == "op":
        if value in ("+", "-"):
            return 1
        if value in ("*", "/", "%"):
            return 2
        if value == "^":
            return 4
    raise ValueError("malformed expression")


def _to_rpn(tokens: list[tuple[str, object]]) -> list[tuple[str, object]]:
    output: list[tuple[str, object]] = []
    ops: list[tuple[str, object]] = []
    expect_operand = True

    for tok in tokens:
        kind = tok[0]

        if kind == "num":
            if not expect_operand:
                raise ValueError("malformed expression")
            output.append(tok)
            expect_operand = False

        elif kind == "lparen":
            if not expect_operand:
                raise ValueError("malformed expression")
            ops.append(tok)
            expect_operand = True

        elif kind == "unary":
            if not expect_operand:
                raise ValueError("malformed expression")
            ops.append(tok)

        elif kind == "op":
            if expect_operand:
                raise ValueError("malformed expression")
            while ops and ops[-1][0] != "lparen":
                top = ops[-1]
                if _precedence(top) > _precedence(tok) or (
                    _precedence(top) == _precedence(tok) and tok != ("op", "^")
                ):
                    output.append(ops.pop())
                else:
                    break
            ops.append(tok)
            expect_operand = True

        elif kind == "rparen":
            if expect_operand:
                raise ValueError("malformed expression")
            while ops and ops[-1][0] != "lparen":
                output.append(ops.pop())
            if not ops or ops[-1][0] != "lparen":
                raise ValueError("unbalanced parentheses")
            ops.pop()
            expect_operand = False

        else:
            raise ValueError("malformed expression")

    if expect_operand:
        raise ValueError("malformed expression")

    while ops:
        top = ops.pop()
        if top[0] == "lparen":
            raise ValueError("unbalanced parentheses")
        output.append(top)

    return output


def _compute_rpn(rpn: list[tuple[str, object]]) -> float:
    stack: list[float] = []

    for tok in rpn:
        kind = tok[0]

        if kind == "num":
            stack.append(float(tok[1]))

        elif kind == "unary":
            if not stack:
                raise ValueError("malformed expression")
            stack.append(-stack.pop())

        elif kind == "op":
            if len(stack) < 2:
                raise ValueError("malformed expression")
            right = stack.pop()
            left = stack.pop()
            op = tok[1]

            if op == "+":
                stack.append(left + right)
            elif op == "-":
                stack.append(left - right)
            elif op == "*":
                stack.append(left * right)
            elif op == "/":
                if right == 0.0:
                    raise ValueError("division by zero")
                stack.append(left / right)
            elif op == "%":
                if right == 0.0:
                    raise ValueError("modulo by zero")
                stack.append(left % right)
            elif op == "^":
                stack.append(_pow(left, right))
            else:
                raise ValueError("malformed expression")

        else:
            raise ValueError("malformed expression")

    if len(stack) != 1:
        raise ValueError("malformed expression")

    return float(stack[0])


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    var_map = variables if variables is not None else {}
    tokens = _tokenize(expr, var_map)
    rpn = _to_rpn(tokens)
    return _compute_rpn(rpn)
