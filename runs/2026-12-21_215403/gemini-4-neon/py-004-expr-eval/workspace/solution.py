from __future__ import annotations

_PRECEDENCE: dict[str, int] = {
    "+": 1,
    "-": 1,
    "*": 2,
    "/": 2,
    "%": 2,
    "u-": 3,
    "^": 4,
}

_RIGHT_ASSOC: set[str] = {"^", "u-"}


def _tokenize(expr: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    n = len(expr)
    i = 0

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
                    raise ValueError(f"Malformed number at position {start}")
                while i < n and "0" <= expr[i] <= "9":
                    i += 1
            tokens.append(("NUMBER", expr[start:i]))
            continue

        if ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_":
            start = i
            i += 1
            while i < n and (
                ("a" <= expr[i] <= "z")
                or ("A" <= expr[i] <= "Z")
                or ("0" <= expr[i] <= "9")
                or expr[i] == "_"
            ):
                i += 1
            tokens.append(("IDENT", expr[start:i]))
            continue

        if ch in "+-*/%^":
            tokens.append(("OP", ch))
            i += 1
            continue

        if ch in "()":
            tokens.append((ch, ch))
            i += 1
            continue

        raise ValueError(f"Unexpected character {ch!r} at position {i}")

    return tokens


def _apply_op(op: str, values: list[float]) -> None:
    if op == "u-":
        if not values:
            raise ValueError("Malformed expression")
        values.append(-values.pop())
        return

    if len(values) < 2:
        raise ValueError("Malformed expression")
    right = values.pop()
    left = values.pop()

    if op == "+":
        values.append(left + right)
    elif op == "-":
        values.append(left - right)
    elif op == "*":
        values.append(left * right)
    elif op == "/":
        if right == 0.0:
            raise ValueError("Division by zero")
        values.append(left / right)
    elif op == "%":
        if right == 0.0:
            raise ValueError("Modulo by zero")
        values.append(left % right)
    elif op == "^":
        try:
            res = left**right
        except ZeroDivisionError as exc:
            raise ValueError("Division by zero") from exc
        if isinstance(res, complex):
            raise ValueError("Complex result is not supported")
        values.append(float(res))
    else:
        raise ValueError(f"Unknown operator: {op!r}")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")

    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")

    vars_map: dict[str, float] = {} if variables is None else variables
    values: list[float] = []
    ops: list[str] = []
    expect_operand = True

    for kind, val in tokens:
        if expect_operand:
            if kind == "NUMBER":
                values.append(float(val))
                expect_operand = False
            elif kind == "IDENT":
                if val not in vars_map:
                    raise ValueError(f"Unknown variable: {val}")
                values.append(float(vars_map[val]))
                expect_operand = False
            elif kind == "(":
                ops.append("(")
            elif kind == "OP" and val == "-":
                ops.append("u-")
            else:
                raise ValueError(f"Unexpected token: {val!r}")
        else:
            if kind == ")":
                while ops and ops[-1] != "(":
                    _apply_op(ops.pop(), values)
                if not ops or ops[-1] != "(":
                    raise ValueError("Unbalanced parentheses")
                ops.pop()
            elif kind == "OP":
                prec = _PRECEDENCE[val]
                right_assoc = val in _RIGHT_ASSOC
                while ops and ops[-1] != "(":
                    top = ops[-1]
                    top_prec = _PRECEDENCE[top]
                    if top_prec > prec or (top_prec == prec and not right_assoc):
                        _apply_op(ops.pop(), values)
                    else:
                        break
                ops.append(val)
                expect_operand = True
            else:
                raise ValueError(f"Unexpected token: {val!r}")

    if expect_operand:
        raise ValueError("Unexpected end of expression")

    while ops:
        top = ops.pop()
        if top == "(":
            raise ValueError("Unbalanced parentheses")
        _apply_op(top, values)

    if len(values) != 1:
        raise ValueError("Malformed expression")

    return float(values[0])
