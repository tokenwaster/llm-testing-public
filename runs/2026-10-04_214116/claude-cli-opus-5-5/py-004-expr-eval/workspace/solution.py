"""Arithmetic expression evaluator using a hand-written recursive descent parser."""

from __future__ import annotations


def _tokenize(expr: str) -> list[tuple[str, object]]:
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")
    tokens: list[tuple[str, object]] = []
    i, n = 0, len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c.isdigit():
            start = i
            while i < n and expr[i].isdigit():
                i += 1
            if i < n and expr[i] == ".":
                i += 1
                if i >= n or not expr[i].isdigit():
                    raise ValueError(f"malformed number at position {start}")
                while i < n and expr[i].isdigit():
                    i += 1
            tokens.append(("num", float(expr[start:i])))
            continue
        if c.isalpha() or c == "_":
            start = i
            while i < n and (expr[i].isalnum() or expr[i] == "_"):
                i += 1
            tokens.append(("name", expr[start:i]))
            continue
        if c in "+-*/%^()":
            tokens.append(("op", c))
            i += 1
            continue
        raise ValueError(f"unexpected character {c!r} at position {i}")
    tokens.append(("end", None))
    return tokens


class _Parser:
    def __init__(self, tokens: list[tuple[str, object]], variables: dict[str, float]):
        self.tokens = tokens
        self.pos = 0
        self.vars = variables

    def peek(self) -> tuple[str, object]:
        return self.tokens[self.pos]

    def advance(self) -> tuple[str, object]:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def is_op(self, ops: str) -> bool:
        kind, val = self.peek()
        return kind == "op" and val in ops

    def parse(self) -> float:
        value = self.expr()
        if self.peek()[0] != "end":
            raise ValueError(f"unexpected token {self.peek()[1]!r}")
        return value

    # expr := term (('+' | '-') term)*
    def expr(self) -> float:
        value = self.term()
        while self.is_op("+-"):
            op = self.advance()[1]
            rhs = self.term()
            value = value + rhs if op == "+" else value - rhs
        return value

    # term := unary (('*' | '/' | '%') unary)*
    def term(self) -> float:
        value = self.unary()
        while self.is_op("*/%"):
            op = self.advance()[1]
            rhs = self.unary()
            if op == "*":
                value = value * rhs
            else:
                if rhs == 0:
                    raise ValueError("division by zero" if op == "/" else "modulo by zero")
                value = value / rhs if op == "/" else value % rhs
        return value

    # unary := '-' unary | power
    def unary(self) -> float:
        if self.is_op("-"):
            self.advance()
            return -self.unary()
        return self.power()

    # power := atom ('^' unary)?   (right-associative; exponent may carry unary minus)
    def power(self) -> float:
        base = self.atom()
        if self.is_op("^"):
            self.advance()
            exponent = self.unary()
            try:
                result = base ** exponent
            except ZeroDivisionError:
                raise ValueError("zero raised to a negative power") from None
            except OverflowError:
                raise ValueError("numeric overflow") from None
            if isinstance(result, complex):
                raise ValueError("result is not a real number")
            return float(result)
        return base

    # atom := number | name | '(' expr ')'
    def atom(self) -> float:
        kind, val = self.advance()
        if kind == "num":
            return float(val)
        if kind == "name":
            if val not in self.vars:
                raise ValueError(f"unknown variable {val!r}")
            try:
                return float(self.vars[val])
            except (TypeError, ValueError):
                raise ValueError(f"variable {val!r} is not numeric") from None
        if kind == "op" and val == "(":
            value = self.expr()
            if not self.is_op(")"):
                raise ValueError("unbalanced parentheses: expected ')'")
            self.advance()
            return value
        if kind == "end":
            raise ValueError("unexpected end of expression")
        raise ValueError(f"unexpected token {val!r}")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    tokens = _tokenize(expr)
    parser = _Parser(tokens, variables or {})
    try:
        result = parser.parse()
    except RecursionError:
        raise ValueError("expression too deeply nested") from None
    except OverflowError:
        raise ValueError("numeric overflow") from None
    return float(result)
