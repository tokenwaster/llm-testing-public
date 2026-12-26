import re

_TOKEN_RE = re.compile(
    r"\s*(?:(?P<num>[0-9]+(?:\.[0-9]+)?)"
    r"|(?P<name>[a-zA-Z_][a-zA-Z0-9_]*)"
    r"|(?P<op>[-+*/%^()]))"
)

_NEG = "neg"  # unary minus marker on the operator stack
_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, _NEG: 3, "^": 4}


def _tokenize(expr: str) -> list[tuple[str, str]]:
    tokens = []
    pos = 0
    end = len(expr.rstrip())
    while pos < end:
        match = _TOKEN_RE.match(expr, pos)
        if match is None:
            raise ValueError(f"unexpected character at or after position {pos}")
        tokens.append((match.lastgroup, match.group(match.lastgroup)))
        pos = match.end()
    return tokens


def _apply(op: str, values: list[float]) -> None:
    right = values.pop()
    if op == _NEG:
        values.append(-right)
        return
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
        try:
            result = left ** right
        except ZeroDivisionError:
            raise ValueError("division by zero: zero raised to a negative power") from None
        except OverflowError:
            raise ValueError("exponentiation result too large") from None
        if isinstance(result, complex):
            raise ValueError("negative base with fractional exponent")
    values.append(result)


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    """Evaluate an arithmetic expression, raising ValueError on any error.

    Uses explicit stacks (shunting-yard) rather than recursion, so nesting
    depth is not limited by the interpreter's recursion limit.
    """
    variables = {} if variables is None else variables
    values: list[float] = []
    ops: list[str] = []
    expect_operand = True

    for kind, text in _tokenize(expr):
        if expect_operand:
            if kind == "num":
                values.append(float(text))
                expect_operand = False
            elif kind == "name":
                if text not in variables:
                    raise ValueError(f"unknown variable: {text}")
                values.append(float(variables[text]))
                expect_operand = False
            elif text == "(":
                ops.append("(")
            elif text == "-":
                ops.append(_NEG)
            else:
                raise ValueError(f"expected an operand, got {text!r}")
        elif text == ")":
            while ops and ops[-1] != "(":
                _apply(ops.pop(), values)
            if not ops:
                raise ValueError("unbalanced parentheses")
            ops.pop()
        elif kind == "op" and text != "(":
            prec = _PRECEDENCE[text]
            while ops and ops[-1] != "(":
                top = _PRECEDENCE[ops[-1]]
                if top > prec or (top == prec and text != "^"):
                    _apply(ops.pop(), values)
                else:
                    break
            ops.append(text)
            expect_operand = True
        else:
            raise ValueError(f"expected an operator, got {text!r}")

    if expect_operand:
        raise ValueError("unexpected end of expression")

    while ops:
        op = ops.pop()
        if op == "(":
            raise ValueError("unbalanced parentheses")
        _apply(op, values)

    return float(values[0])
