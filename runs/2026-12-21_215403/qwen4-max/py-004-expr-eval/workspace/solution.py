"""Arithmetic expression evaluator with a hand-written tokenizer + recursive-descent parser.

Grammar (precedence low -> high):
    expression := term (('+' | '-') term)*
    term       := unary (('*' | '/' | '%') unary)*
    unary      := '-' unary | power
    power      := atom ('^' unary)?          # right-associative, binds tighter than unary '-'
    atom       := NUMBER | NAME | '(' expression ')'
"""

import math

__all__ = ["evaluate"]

_OPERATORS = "+-*/%^()"


def _tokenize(text):
    """Turn the input string into a list of (kind, value) tokens."""
    tokens = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]

        if ch.isspace():
            i += 1
            continue

        if ch in _OPERATORS:
            tokens.append((ch, None))
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            start = i
            while i < n and text[i].isdigit():
                i += 1
            if i < n and text[i] == ".":
                i += 1
                while i < n and text[i].isdigit():
                    i += 1
            literal = text[start:i]
            if literal == "." or literal.count(".") > 1:
                raise ValueError("Malformed number: %r" % literal)
            try:
                value = float(literal)
            except OverflowError:
                raise ValueError("Number out of range: %r" % literal)
            tokens.append(("num", value))
            continue

        if ch.isalpha() or ch == "_":
            start = i
            while i < n and (text[i].isalnum() or text[i] == "_"):
                i += 1
            tokens.append(("name", text[start:i]))
            continue

        raise ValueError("Unexpected character %r at position %d" % (ch, i))

    return tokens


class _Parser:
    def __init__(self, tokens, variables):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    # --- token helpers -------------------------------------------------
    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos][0]
        return None

    def advance(self):
        token = self.tokens[self.pos]
        self.pos += 1
        return token

    def accept(self, kind):
        if self.peek() == kind:
            self.pos += 1
            return True
        return False

    # --- grammar rules -------------------------------------------------
    def parse(self):
        if not self.tokens:
            raise ValueError("Empty expression")
        value = self.expression()
        if self.pos != len(self.tokens):
            raise ValueError("Unexpected trailing token: %r" % (self.tokens[self.pos],))
        return value

    def expression(self):
        value = self.term()
        while True:
            kind = self.peek()
            if kind == "+":
                self.advance()
                value = value + self.term()
            elif kind == "-":
                self.advance()
                value = value - self.term()
            else:
                return value

    def term(self):
        value = self.unary()
        while True:
            kind = self.peek()
            if kind == "*":
                self.advance()
                value = value * self.unary()
            elif kind == "/":
                self.advance()
                divisor = self.unary()
                if divisor == 0.0:
                    raise ValueError("Division by zero")
                value = value / divisor
            elif kind == "%":
                self.advance()
                divisor = self.unary()
                if divisor == 0.0:
                    raise ValueError("Modulo by zero")
                value = math.fmod(value, divisor) if False else value % divisor
            else:
                return value

    def unary(self):
        if self.accept("-"):
            return -self.unary()
        return self.power()

    def power(self):
        base = self.atom()
        if self.accept("^"):
            exponent = self.unary()  # right-associative; allows 2^-3
            try:
                result = math.pow(base, exponent)
            except ValueError:
                raise ValueError("Invalid exponentiation: %r ^ %r" % (base, exponent))
            except OverflowError:
                raise ValueError("Numeric overflow in exponentiation")
            return result
        return base

    def atom(self):
        kind = self.peek()

        if kind == "num":
            return self.advance()[1]

        if kind == "name":
            name = self.advance()[1]
            if name not in self.variables:
                raise ValueError("Unknown variable: %r" % name)
            try:
                return float(self.variables[name])
            except (TypeError, ValueError):
                raise ValueError("Variable %r is not a number" % name)

        if kind == "(":
            self.advance()
            value = self.expression()
            if not self.accept(")"):
                raise ValueError("Unbalanced parentheses: missing ')'")
            return value

        if kind == ")":
            raise ValueError("Unbalanced parentheses: unexpected ')'")

        if kind is None:
            raise ValueError("Unexpected end of expression")

        raise ValueError("Unexpected token %r" % kind)


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    """Evaluate an arithmetic expression and return the result as a float.

    Raises ValueError on malformed syntax, unbalanced parentheses,
    unknown variables, or division/modulo by zero.
    """
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")

    if variables is None:
        variables = {}
    if not isinstance(variables, dict):
        raise ValueError("variables must be a dict or None")

    tokens = _tokenize(expr)
    parser = _Parser(tokens, variables)
    result = parser.parse()

    if isinstance(result, complex):
        raise ValueError("Expression produced a non-real result")

    return float(result)
