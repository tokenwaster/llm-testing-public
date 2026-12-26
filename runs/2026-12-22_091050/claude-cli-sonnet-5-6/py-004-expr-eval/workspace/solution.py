import math
import re

_TOKEN = re.compile(
    r"\s*(?:(?P<num>[0-9]+(?:\.[0-9]+)?)"
    r"|(?P<name>[a-zA-Z_][a-zA-Z0-9_]*)"
    r"|(?P<op>[-+*/%^()]))"
)

# "neg" is unary minus: tighter than * / %, looser than ^
_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "neg": 3, "^": 4}


def _apply(op: str, values: list[float]) -> None:
    if op == "neg":
        values[-1] = -values[-1]
        return
    b = values.pop()
    a = values.pop()
    if op == "+":
        result = a + b
    elif op == "-":
        result = a - b
    elif op == "*":
        result = a * b
    elif op in ("/", "%"):
        if b == 0:
            raise ValueError("division or modulo by zero")
        result = a / b if op == "/" else a % b
    else:
        try:
            result = math.pow(a, b)
        except OverflowError as exc:
            raise ValueError("numeric overflow") from exc
    values.append(result)


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    variables = variables or {}
    values: list[float] = []
    ops: list[str] = []
    expect_operand = True
    pos = 0
    end = len(expr.rstrip())

    while pos < end:
        match = _TOKEN.match(expr, pos)
        if match is None:
            raise ValueError(f"invalid character at position {pos}")
        pos = match.end()
        kind = match.lastgroup
        token = match.group(kind)

        if expect_operand:
            if kind == "num":
                values.append(float(token))
                expect_operand = False
            elif kind == "name":
                if token not in variables:
                    raise ValueError(f"unknown variable: {token}")
                values.append(float(variables[token]))
                expect_operand = False
            elif token == "(":
                ops.append(token)
            elif token == "-":
                ops.append("neg")
            else:
                raise ValueError(f"unexpected token: {token}")
        elif token == ")":
            while ops and ops[-1] != "(":
                _apply(ops.pop(), values)
            if not ops:
                raise ValueError("unbalanced parentheses")
            ops.pop()
        elif token in _PRECEDENCE:
            precedence = _PRECEDENCE[token]
            while ops and ops[-1] != "(":
                top = _PRECEDENCE[ops[-1]]
                if top < precedence or (top == precedence and token == "^"):
                    break
                _apply(ops.pop(), values)
            ops.append(token)
            expect_operand = True
        else:
            raise ValueError(f"unexpected token: {token}")

    if expect_operand:
        raise ValueError("unexpected end of expression")

    while ops:
        op = ops.pop()
        if op == "(":
            raise ValueError("unbalanced parentheses")
        _apply(op, values)

    return float(values[0])
