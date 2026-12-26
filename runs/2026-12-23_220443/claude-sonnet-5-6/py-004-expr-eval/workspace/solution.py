"""Arithmetic expression evaluator using an iterative shunting-yard parser.

The parser uses explicit stacks instead of recursion, so arbitrarily deep
nesting and long chains of unary minus do not hit Python's recursion limit.
"""

from __future__ import annotations

import string

_DIGITS = frozenset(string.digits)
_NAME_START = frozenset(string.ascii_letters + "_")
_NAME_CHARS = _NAME_START | _DIGITS

# "neg" is unary minus: tighter than * / %, looser than ^.
_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "neg": 3, "^": 4}


def _scan(expr: str, pos: int, allowed: frozenset) -> int:
    """Return the first index at or after pos whose character is not allowed."""
    while pos < len(expr) and expr[pos] in allowed:
        pos += 1
    return pos


def _apply(op: str, values: list) -> None:
    """Apply an operator to the top of the value stack."""
    if op == "neg":
        values.append(-values.pop())
        return

    right = values.pop()
    left = values.pop()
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
    except ZeroDivisionError:
        raise ValueError("division or modulo by zero") from None
    except OverflowError:
        raise ValueError("numeric overflow") from None

    if isinstance(result, complex):
        raise ValueError("result is not a real number")
    values.append(result)


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    """Evaluate an arithmetic expression and return the result as a float.

    Raises ValueError for malformed syntax, unbalanced parentheses, unknown
    variables, division or modulo by zero, and non-representable results.
    """
    variables = variables or {}
    values: list[float] = []
    operators: list[str] = []
    expect_operand = True
    pos = 0

    while pos < len(expr):
        char = expr[pos]

        if char.isspace():
            pos += 1
        elif expect_operand:
            if char in _DIGITS:
                end = _scan(expr, pos, _DIGITS)
                if end < len(expr) and expr[end] == ".":
                    fraction_start = end + 1
                    end = _scan(expr, fraction_start, _DIGITS)
                    if end == fraction_start:
                        raise ValueError("digits expected after decimal point")
                values.append(float(expr[pos:end]))
                expect_operand = False
                pos = end
            elif char in _NAME_START:
                end = _scan(expr, pos, _NAME_CHARS)
                name = expr[pos:end]
                if name not in variables:
                    raise ValueError(f"unknown variable: {name}")
                values.append(float(variables[name]))
                expect_operand = False
                pos = end
            elif char == "-":
                # Prefix operators never cause earlier operators to be applied.
                operators.append("neg")
                pos += 1
            elif char == "(":
                operators.append(char)
                pos += 1
            else:
                raise ValueError(f"unexpected character at position {pos}")
        elif char == ")":
            while operators and operators[-1] != "(":
                _apply(operators.pop(), values)
            if not operators:
                raise ValueError("unbalanced parentheses")
            operators.pop()
            pos += 1
        elif char in "+-*/%^":
            precedence = _PRECEDENCE[char]
            while operators and operators[-1] != "(":
                top = _PRECEDENCE[operators[-1]]
                if top < precedence or (top == precedence and char == "^"):
                    break
                _apply(operators.pop(), values)
            operators.append(char)
            expect_operand = True
            pos += 1
        else:
            raise ValueError(f"operator expected at position {pos}")

    if expect_operand:
        raise ValueError("unexpected end of expression")

    while operators:
        op = operators.pop()
        if op == "(":
            raise ValueError("unbalanced parentheses")
        _apply(op, values)

    return float(values[0])
