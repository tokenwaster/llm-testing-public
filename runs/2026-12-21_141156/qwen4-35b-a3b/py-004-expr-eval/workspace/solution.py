"""solution.py -- a small, dependency-free arithmetic expression evaluator.

The evaluator is a hand-written lexer plus a recursive-descent parser.  It
never calls ``eval``/``exec`` and never imports (or relies upon) a parsing
library.

Grammar, from lowest to highest precedence::

    expression := term      (('+' | '-') term)*          # left-associative
    term       := unary     (('*' | '/' | '%') unary)*   # left-associative
    unary      := ('+' | '-') unary | power              # unary minus: any number
    power      := atom ('^' unary)?                      # '^': right-associative
    atom       := NUMBER | NAME | '(' expression ')'

Because ``unary`` sits *below* ``power`` in the hierarchy, unary minus binds
more loosely than exponentiation, so ``-2^2 == -4`` while ``(-2)^2 == 4``.

Errors (always ``ValueError``): malformed syntax, unbalanced parentheses,
unknown variables, division or modulo by zero.  The result is always a
``float``.
"""

from __future__ import annotations

import math

__all__ = ["evaluate"]


# --------------------------------------------------------------------------- #
# Lexer
# --------------------------------------------------------------------------- #

_DIGITS = frozenset("0123456789")
_LETTERS = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_")
_NAME_CHARS = _LETTERS | _DIGITS
_OPERATORS = frozenset("+-*/%^")

_NUM = "NUMBER"
_NAME = "NAME"
_OP = "OPERATOR"
_LPAREN = "LPAREN"
_RPAREN = "RPAREN"
_EOF = "EOF"


def _tokenize(text):
    """Split *text* into a list of ``(kind, value, position)`` tuples.

    The last token is always an ``(_EOF, None, len(text))`` sentinel.
    """
    tokens = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            i += 1
            continue
        start = i
        if ch in _DIGITS:
            # integer part
            while i < n and text[i] in _DIGITS:
                i += 1
            # optional fractional part (at least one digit came before '.')
            if i < n and text[i] == ".":
                i += 1
                while i < n and text[i] in _DIGITS:
                    i += 1
            tokens.append((_NUM, float(text[start:i]), start))
        elif ch in _LETTERS:
            while i < n and text[i] in _NAME_CHARS:
                i += 1
            tokens.append((_NAME, text[start:i], start))
        elif ch == "(":
            tokens.append((_LPAREN, ch, start))
            i += 1
        elif ch == ")":
            tokens.append((_RPAREN, ch, start))
            i += 1
        elif ch in _OPERATORS:
            tokens.append((_OP, ch, start))
            i += 1
        else:
            raise ValueError(
                "unexpected character %r at position %d" % (ch, start)
            )
    tokens.append((_EOF, None, n))
    return tokens


# --------------------------------------------------------------------------- #
# Numeric helpers
# --------------------------------------------------------------------------- #

def _overflow_sign(base, exponent):
    """Sign of an overflowing power (``inf`` or ``-inf``)."""
    try:
        integral = float(exponent).is_integer()
        if base < 0 and integral and int(exponent) % 2 == 1:
            return -math.inf
    except (TypeError, ValueError, OverflowError):
        pass
    return math.inf


def _power(base, exponent):
    """Right-associative exponentiation that always yields a real ``float``."""
    try:
        result = base ** exponent
    except ZeroDivisionError:
        raise ValueError("zero cannot be raised to a negative power") from None
    except OverflowError:
        return _overflow_sign(base, exponent)

    # ``(-8) ** 0.5`` yields a complex number in CPython; reject that, but
    # keep results that are real up to floating point noise.
    if isinstance(result, complex):
        if abs(result.imag) <= 1e-12 * max(1.0, abs(result.real)):
            result = result.real
        else:
            raise ValueError(
                "negative base cannot be raised to a fractional exponent"
            )
    try:
        return float(result)
    except OverflowError:
        return _overflow_sign(base, exponent)


def _as_float(value, name):
    """Coerce a variable's value to ``float``."""
    if isinstance(value, bool):
        return float(value)
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(
            "variable %r does not have a numeric value" % (name,)
        ) from None


# --------------------------------------------------------------------------- #
# Parser
# --------------------------------------------------------------------------- #

class _Parser:
    """Recursive-descent parser over the token list produced by ``_tokenize``."""

    def __init__(self, tokens, variables):
        self._tokens = tokens
        self._pos = 0
        self._variables = variables

    # -- token helpers ---------------------------------------------------- #

    def _peek(self):
        return self._tokens[self._pos]

    def _advance(self):
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    @staticmethod
    def _describe(token):
        kind, value, _pos = token
        if kind == _EOF:
            return "end of expression"
        return repr(value)

    def _fail(self, message):
        token = self._peek()
        raise ValueError(
            "%s at position %d (found %s)"
            % (message, token[2], self._describe(token))
        )

    def _at_operator(self, *ops):
        kind, value, _pos = self._peek()
        return kind == _OP and value in ops

    # -- grammar rules ---------------------------------------------------- #

    def parse(self):
        value = self._parse_expression()
        if self._peek()[0] != _EOF:
            self._fail("unexpected token")
        return value

    def _parse_expression(self):
        value = self._parse_term()
        while self._at_operator("+", "-"):
            op = self._advance()[1]
            rhs = self._parse_term()
            if op == "+":
                value = value + rhs
            else:
                value = value - rhs
        return value

    def _parse_term(self):
        value = self._parse_unary()
        while True:
            if self._at_operator("*"):
                self._advance()
                rhs = self._parse_unary()
                value = value * rhs
            elif self._at_operator("/"):
                self._advance()
                pos = self._peek()[2]
                rhs = self._parse_unary()
                if rhs == 0.0:
                    raise ValueError(
                        "division by zero at position %d" % (pos,)
                    )
                value = value / rhs
            elif self._at_operator("%"):
                self._advance()
                pos = self._peek()[2]
                rhs = self._parse_unary()
                if rhs == 0.0:
                    raise ValueError(
                        "modulo by zero at position %d" % (pos,)
                    )
                value = value % rhs
            else:
                return value

    def _parse_unary(self):
        if self._at_operator("-"):
            self._advance()
            return -self._parse_unary()
        if self._at_operator("+"):
            self._advance()
            return self._parse_unary()
        return self._parse_power()

    def _parse_power(self):
        base = self._parse_atom()
        if self._at_operator("^"):
            self._advance()
            exponent = self._parse_unary()   # right-associative
            return _power(base, exponent)
        return base

    def _parse_atom(self):
        kind, value, pos = self._peek()
        if kind == _NUM:
            self._advance()
            return value
        if kind == _NAME:
            self._advance()
            if value not in self._variables:
                raise ValueError(
                    "unknown variable %r at position %d" % (value, pos)
                )
            return self._variables[value]
        if kind == _LPAREN:
            self._advance()
            inner = self._parse_expression()
            if self._peek()[0] != _RPAREN:
                self._fail("missing closing parenthesis")
            self._advance()
            return inner
        self._fail("unexpected token")


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #

def evaluate(expr, variables=None):
    """Evaluate the arithmetic expression *expr* and return a ``float``.

    Supported: integer and decimal numbers, the binary operators ``+ - * / %``
    (left-associative) and ``^`` (right-associative exponentiation), unary
    ``+``/``-`` (repeatable, binds looser than ``^``), arbitrarily nested
    parentheses, and variable names resolved from *variables*.  Whitespace is
    allowed anywhere between tokens.

    Raises ``ValueError`` for malformed syntax, unbalanced parentheses,
    unknown variables, or division / modulo by zero.
    """
    if isinstance(expr, (bytes, bytearray)):
        try:
            expr = expr.decode("ascii")
        except UnicodeDecodeError:
            raise ValueError("expression must be a string") from None
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")

    scope = {}
    if variables:
        try:
            items = list(variables.items())
        except AttributeError:
            raise ValueError("variables must be a mapping of names to numbers")
        from None
        for name, value in items:
            scope[name] = _as_float(value, name)

    tokens = _tokenize(expr)
    result = _Parser(tokens, scope).parse()
    return float(result)
