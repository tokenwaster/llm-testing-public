_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "neg": 3, "^": 4}

_DIGITS = frozenset("0123456789")
_NAME_START = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"
)
_NAME_CHARS = _NAME_START | _DIGITS


def _tokenize(expr):
    """Return a list of (kind, text) tokens; kind is 'num', 'name' or 'op'."""
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch in _DIGITS:
            start = i
            while i < n and expr[i] in _DIGITS:
                i += 1
            if i < n and expr[i] == ".":
                i += 1
                frac_start = i
                while i < n and expr[i] in _DIGITS:
                    i += 1
                if i == frac_start:
                    raise ValueError(f"malformed number at position {start}")
            tokens.append(("num", expr[start:i]))
        elif ch in _NAME_START:
            start = i
            while i < n and expr[i] in _NAME_CHARS:
                i += 1
            tokens.append(("name", expr[start:i]))
        elif ch in "+-*/%^()":
            tokens.append(("op", ch))
            i += 1
        else:
            raise ValueError(f"unexpected character {ch!r} at position {i}")
    return tokens


def _apply(op, values):
    """Apply an operator to the top of the value stack."""
    if op == "neg":
        values.append(-values.pop())
        return
    b = values.pop()
    a = values.pop()
    try:
        if op == "+":
            result = a + b
        elif op == "-":
            result = a - b
        elif op == "*":
            result = a * b
        elif op == "/":
            result = a / b
        elif op == "%":
            result = a % b
        else:
            result = a ** b
    except ZeroDivisionError:
        raise ValueError("division by zero") from None
    except OverflowError:
        raise ValueError("numeric overflow") from None
    if isinstance(result, complex):
        raise ValueError("result is not a real number")
    values.append(result)


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    """Evaluate an arithmetic expression, raising ValueError on any error."""
    if variables is None:
        variables = {}

    # Explicit stacks (no recursion), so nesting depth is not limited.
    values = []
    ops = []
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
                ops.append("neg")
            else:
                raise ValueError(f"expected an operand, got {text!r}")
        else:
            if kind != "op" or text == "(":
                raise ValueError(f"expected an operator, got {text!r}")
            if text == ")":
                while ops and ops[-1] != "(":
                    _apply(ops.pop(), values)
                if not ops:
                    raise ValueError("unbalanced parentheses")
                ops.pop()
            else:
                prec = _PRECEDENCE[text]
                while ops and ops[-1] != "(":
                    top = _PRECEDENCE[ops[-1]]
                    if top > prec or (top == prec and text != "^"):
                        _apply(ops.pop(), values)
                    else:
                        break
                ops.append(text)
                expect_operand = True

    if expect_operand:
        raise ValueError("unexpected end of expression")

    while ops:
        op = ops.pop()
        if op == "(":
            raise ValueError("unbalanced parentheses")
        _apply(op, values)

    return float(values[0])
