from __future__ import annotations


def _is_digit(ch: str) -> bool:
    return "0" <= ch <= "9"


def _is_start(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_"


def _is_alnum(ch: str) -> bool:
    return _is_start(ch) or _is_digit(ch)


def _tokenize(expr: str) -> list[tuple[str, str | float]]:
    tokens: list[tuple[str, str | float]] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if _is_digit(ch) or (ch == "." and i + 1 < n and _is_digit(expr[i + 1])):
            j = i
            while j < n and _is_digit(expr[j]):
                j += 1
            if j < n and expr[j] == ".":
                j += 1
                while j < n and _is_digit(expr[j]):
                    j += 1
            tokens.append(("num", float(expr[i:j])))
            i = j
            continue

        if _is_start(ch):
            j = i + 1
            while j < n and _is_alnum(expr[j]):
                j += 1
            tokens.append(("var", expr[i:j]))
            i = j
            continue

        if ch in "+-*/%^":
            tokens.append(("op", ch))
            i += 1
            continue

        if ch == "(":
            tokens.append(("(", "("))
            i += 1
            continue

        if ch == ")":
            tokens.append((")", ")"))
            i += 1
            continue

        raise ValueError(f"Unexpected character {ch!r} at position {i}")

    return tokens


class _Parser:
    def __init__(
        self,
        tokens: list[tuple[str, str | float]],
        variables: dict[str, float] | None,
    ) -> None:
        self.tokens = tokens
        self.pos = 0
        self.variables = {} if variables is None else variables

    def peek(self) -> tuple[str, str | float]:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return ("", "")

    def advance(self) -> tuple[str, str | float]:
        token = self.peek()
        self.pos += 1
        return token

    def parse_expression(self) -> float:
        value = self.parse_term()
        while True:
            kind, op = self.peek()
            if kind == "op" and op in ("+", "-"):
                self.advance()
                rhs = self.parse_term()
                if op == "+":
                    value += rhs
                else:
                    value -= rhs
            else:
                return value

    def parse_term(self) -> float:
        value = self.parse_factor()
        while True:
            kind, op = self.peek()
            if kind == "op" and op in ("*", "/", "%"):
                self.advance()
                rhs = self.parse_factor()
                if op == "*":
                    value *= rhs
                elif op == "/":
                    if rhs == 0.0:
                        raise ValueError("Division by zero")
                    value /= rhs
                else:
                    if rhs == 0.0:
                        raise ValueError("Modulo by zero")
                    value %= rhs
            else:
                return value

    def parse_factor(self) -> float:
        kind, op = self.peek()
        if kind == "op" and op == "-":
            self.advance()
            return -self.parse_factor()
        return self.parse_power()

    def parse_power(self) -> float:
        base = self.parse_primary()
        kind, op = self.peek()
        if kind == "op" and op == "^":
            self.advance()
            exponent = self.parse_factor()
            try:
                return base ** exponent
            except ZeroDivisionError as exc:
                raise ValueError("Division by zero in exponentiation") from exc
        return base

    def parse_primary(self) -> float:
        kind, value = self.peek()

        if kind == "num":
            self.advance()
            return float(value)

        if kind == "var":
            self.advance()
            if value not in self.variables:
                raise ValueError(f"Unknown variable {value!r}")
            return float(self.variables[value])

        if kind == "(":
            self.advance()
            result = self.parse_expression()
            kind, value = self.peek()
            if kind != ")":
                raise ValueError("Unbalanced parentheses")
            self.advance()
            return result

        raise ValueError("Malformed expression")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    tokens = _tokenize(expr)
    parser = _Parser(tokens, variables)
    result = parser.parse_expression()
    if parser.pos != len(tokens):
        raise ValueError("Malformed expression")
    return float(result)
