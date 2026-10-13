"""A hand-written recursive-descent parser and evaluator for arithmetic
expressions (no eval/exec/ast or parsing libraries are used).

Grammar (whitespace may appear between any tokens):

    expression     : additive
    additive       : multiplicative (('+' | '-') multiplicative)*
    multiplicative : unary (('*' | '/' | '%') unary)*
    unary          : '-' unary | power
    power          : primary ('^' unary)?          # right-associative
    primary        : NUMBER | NAME | '(' expression ')'

Notes:
  * '^' is exponentiation and is right-associative: 2^3^2 == 512.
  * Unary minus binds looser than '^' (so -2^2 == -(2^2) == -4) but tighter
    than '* / %'; it may be repeated: --3 == 3.
  * All errors (malformed syntax, unbalanced parentheses, unknown variables,
    division/modulo by zero, numeric domain errors) raise ValueError.
"""

from __future__ import annotations

_DIGITS = frozenset("0123456789")
_SYMBOLS = frozenset("+-*/%^()")


def _is_digit(ch: str) -> bool:
    return ch in _DIGITS


def _is_ident_start(ch: str) -> bool:
    return ch == "_" or "a" <= ch <= "z" or "A" <= ch <= "Z"


def _is_ident_char(ch: str) -> bool:
    return _is_ident_start(ch) or _is_digit(ch)


def _tokenize(expr: str):
    """Convert *expr* into a list of (kind, value) tokens."""
    tokens = []
    i, n = 0, len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
            continue
        # Number: digits with an optional decimal point.
        if _is_digit(ch) or (ch == "." and i + 1 < n and _is_digit(expr[i + 1])):
            j = i
            while j < n and (_is_digit(expr[j]) or expr[j] == "."):
                j += 1
            text = expr[i:j]
            if text.count(".") > 1:
                raise ValueError(f"Malformed number: {text!r}")
            tokens.append(("num", float(text)))
            i = j
            continue
        # Identifier: [a-zA-Z_][a-zA-Z0-9_]*
        if _is_ident_start(ch):
            j = i + 1
            while j < n and _is_ident_char(expr[j]):
                j += 1
            tokens.append(("name", expr[i:j]))
            i = j
            continue
        # Operator or parenthesis.
        if ch in _SYMBOLS:
            tokens.append(("op", ch))
            i += 1
            continue
        raise ValueError(f"Unexpected character {ch!r} in expression")
    return tokens


class _Parser:
    """Recursive-descent parser that evaluates to a float."""

    def __init__(self, tokens, variables):
        self._tokens = tokens
        self._pos = 0
        self._vars = variables

    # -- token helpers ---------------------------------------------------
    def _peek(self):
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return (None, None)

    def _advance(self):
        token = self._peek()
        self._pos += 1
        return token

    # -- entry point -------------------------------------------------------
    def parse(self) -> float:
        if not self._tokens:
            raise ValueError("Malformed expression: empty input")
        value = self._additive()
        if self._pos != len(self._tokens):
            _, text = self._tokens[self._pos]
            raise ValueError(f"Unexpected token {text!r}")
        return value

    # -- grammar rules -------------------------------------------------------
    def _additive(self) -> float:
        value = self._multiplicative()
        while True:
            kind, op = self._peek()
            if kind != "op" or op not in ("+", "-"):
                return value
            self._pos += 1
            rhs = self._multiplicative()
            value = value + rhs if op == "+" else value - rhs

    def _multiplicative(self) -> float:
        value = self._unary()
        while True:
            kind, op = self._peek()
            if kind != "op" or op not in ("*", "/", "%"):
                return value
            self._pos += 1
            rhs = self._unary()
            if op == "*":
                value = value * rhs
            elif op == "/":
                if rhs == 0.0:
                    raise ValueError("Division by zero")
                value = value / rhs
            else:  # '%'
                if rhs == 0.0:
                    raise ValueError("Modulo by zero")
                value = value % rhs

    def _unary(self) -> float:
        negated = False
        while self._peek() == ("op", "-"):
            self._pos += 1
            negated = not negated
        value = self._power()
        return -value if negated else value

    def _power(self) -> float:
        base = self._primary()
        kind, op = self._peek()
        if kind == "op" and op == "^":
            self._pos += 1
            exponent = self._unary()  # right-associative; also allows 2^-3
            return self._pow(base, exponent)
        return base

    @staticmethod
    def _pow(base: float, exponent: float) -> float:
        try:
            result = base ** exponent
        except ZeroDivisionError:
            raise ValueError(
                "Division by zero: zero raised to a negative power"
            ) from None
        except OverflowError:
            raise ValueError("Numerical result out of range") from None
        if isinstance(result, complex):
            raise ValueError("Negative base raised to a fractional power")
        return float(result)

    def _primary(self) -> float:
        kind, value = self._advance()
        if kind == "num":
            return float(value)
        if kind == "name":
            if value not in self._vars:
                raise ValueError(f"Unknown variable: {value!r}")
            try:
                return float(self._vars[value])
            except (TypeError, ValueError):
                raise ValueError(
                    f"Variable {value!r} has a non-numeric value"
                ) from None
        if kind == "op" and value == "(":
            inner = self._additive()
            kind, value = self._peek()
            if kind != "op" or value != ")":
                raise ValueError("Unbalanced parentheses: expected ')'")
            self._pos += 1
            return inner
        if value is None:
            raise ValueError("Unexpected end of expression")
        raise ValueError(f"Unexpected token {value!r}")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    """Evaluate the arithmetic expression *expr* and return a float.

    Supports integers and decimals, the binary operators ``+ - * / % ^``
    (with ``^`` being right-associative exponentiation), repeated unary
    minus (which binds looser than ``^``: ``-2^2 == -4``), arbitrarily
    nested parentheses, variable names resolved from *variables*, and
    arbitrary whitespace between tokens.

    Raises:
        ValueError: for malformed syntax, unbalanced parentheses, unknown
            variables, division or modulo by zero, and numeric domain
            errors.

    Returns:
        The value of the expression as a float.
    """
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")
    if variables is None:
        variables = {}
    tokens = _tokenize(expr)
    return float(_Parser(tokens, variables).parse())
