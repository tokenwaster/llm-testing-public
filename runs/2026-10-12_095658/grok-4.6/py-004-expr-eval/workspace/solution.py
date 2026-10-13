from typing import Any


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    vars_map: dict[str, float] = variables if variables is not None else {}
    tokens = _tokenize(expr)
    parser = _Parser(tokens, vars_map)
    return parser.parse()


def _tokenize(expr: str) -> list[tuple[str, Any]]:
    tokens: list[tuple[str, Any]] = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c in "+-*/%^()":
            tokens.append((c, c))
            i += 1
            continue
        if c.isdigit():
            start = i
            while i < n and expr[i].isdigit():
                i += 1
            if i < n and expr[i] == ".":
                i += 1
                if i >= n or not expr[i].isdigit():
                    raise ValueError("malformed syntax")
                while i < n and expr[i].isdigit():
                    i += 1
            tokens.append(("NUM", float(expr[start:i])))
            continue
        if c.isalpha() or c == "_":
            start = i
            i += 1
            while i < n and (expr[i].isalnum() or expr[i] == "_"):
                i += 1
            tokens.append(("ID", expr[start:i]))
            continue
        raise ValueError("malformed syntax")
    tokens.append(("EOF", None))
    return tokens


class _Parser:
    def __init__(self, tokens: list[tuple[str, Any]], variables: dict[str, float]) -> None:
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    def peek(self) -> tuple[str, Any]:
        return self.tokens[self.pos]

    def consume(self, expected: str | None = None) -> tuple[str, Any]:
        tok = self.tokens[self.pos]
        if expected is not None and tok[0] != expected:
            raise ValueError("malformed syntax")
        self.pos += 1
        return tok

    def parse(self) -> float:
        value = self.parse_expr()
        if self.peek()[0] != "EOF":
            raise ValueError("malformed syntax")
        return float(value)

    def parse_expr(self) -> float:
        left = self.parse_term()
        while self.peek()[0] in ("+", "-"):
            op = self.consume()[0]
            right = self.parse_term()
            left = left + right if op == "+" else left - right
        return left

    def parse_term(self) -> float:
        left = self.parse_factor()
        while self.peek()[0] in ("*", "/", "%"):
            op = self.consume()[0]
            right = self.parse_factor()
            if op == "*":
                left = left * right
            elif op == "/":
                if right == 0:
                    raise ValueError("division by zero")
                left = left / right
            else:
                if right == 0:
                    raise ValueError("division by zero")
                left = left % right
        return left

    def parse_factor(self) -> float:
        if self.peek()[0] == "-":
            self.consume()
            return -self.parse_factor()
        return self.parse_power()

    def parse_power(self) -> float:
        left = self.parse_primary()
        if self.peek()[0] == "^":
            self.consume()
            right = self.parse_factor()
            try:
                result = left ** right
            except ZeroDivisionError:
                raise ValueError("division by zero") from None
            except OverflowError:
                raise ValueError("malformed syntax") from None
            if isinstance(result, complex):
                raise ValueError("malformed syntax")
            return float(result)
        return left

    def parse_primary(self) -> float:
        tok = self.peek()
        t = tok[0]
        if t == "NUM":
            self.consume()
            return float(tok[1])
        if t == "ID":
            self.consume()
            name = tok[1]
            if name not in self.variables:
                raise ValueError("unknown variable")
            return float(self.variables[name])
        if t == "(":
            self.consume()
            value = self.parse_expr()
            if self.peek()[0] != ")":
                raise ValueError("unbalanced parentheses")
            self.consume()
            return value
        raise ValueError("malformed syntax")
