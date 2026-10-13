from __future__ import annotations

import math


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    variables = variables or {}
    tokens = _tokenize(expr)
    value = _Parser(tokens, variables).parse()
    return float(value)


def _is_digit(c: str) -> bool:
    return "0" <= c <= "9"


def _is_alpha(c: str) -> bool:
    return c == "_" or ("a" <= c <= "z") or ("A" <= c <= "Z")


def _tokenize(expr: str) -> list[tuple[str, object]]:
    tokens: list[tuple[str, object]] = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
        elif c in "+-*/%^()":
            tokens.append((c, c))
            i += 1
        elif _is_digit(c) or c == ".":
            start = i
            while i < n and (_is_digit(expr[i]) or expr[i] == "."):
                i += 1
            text = expr[start:i]
            if text == "." or text.count(".") > 1:
                raise ValueError(f"malformed number {text!r}")
            tokens.append(("num", float(text)))
        elif _is_alpha(c):
            start = i
            while i < n and (_is_alpha(expr[i]) or _is_digit(expr[i])):
                i += 1
            tokens.append(("name", expr[start:i]))
        else:
            raise ValueError(f"unexpected character {c!r}")
    return tokens


class _Parser:
    def __init__(self, tokens: list[tuple[str, object]], variables: dict[str, float]):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    def _peek(self) -> str | None:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos][0]
        return None

    def _advance(self) -> tuple[str, object]:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse(self) -> float:
        if not self.tokens:
            raise ValueError("empty expression")
        value = self._expr()
        if self.pos != len(self.tokens):
            raise ValueError("unexpected token")
        return value

    def _expr(self) -> float:
        value = self._term()
        while self._peek() in ("+", "-"):
            op = self._advance()[0]
            right = self._term()
            value = value + right if op == "+" else value - right
        return value

    def _term(self) -> float:
        value = self._unary()
        while self._peek() in ("*", "/", "%"):
            op = self._advance()[0]
            right = self._unary()
            if op == "*":
                value = value * right
            elif op == "/":
                if right == 0:
                    raise ValueError("division by zero")
                value = value / right
            else:
                if right == 0:
                    raise ValueError("modulo by zero")
                value = value % right
        return value

    def _unary(self) -> float:
        if self._peek() == "-":
            self._advance()
            return -self._unary()
        return self._power()

    def _power(self) -> float:
        base = self._primary()
        if self._peek() == "^":
            self._advance()
            exponent = self._unary()
            try:
                return math.pow(base, exponent)
            except OverflowError:
                raise ValueError("numeric overflow") from None
        return base

    def _primary(self) -> float:
        kind = self._peek()
        if kind == "num":
            return self._advance()[1]
        if kind == "name":
            name = self._advance()[1]
            if name not in self.variables:
                raise ValueError(f"unknown variable {name!r}")
            return float(self.variables[name])
        if kind == "(":
            self._advance()
            value = self._expr()
            if self._peek() != ")":
                raise ValueError("unbalanced parentheses")
            self._advance()
            return value
        raise ValueError("unexpected token or end of expression")
