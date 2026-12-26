from typing import Optional


Token = tuple[str, str]


def _tokenize(expr: str) -> list[Token]:
    tokens: list[Token] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch.isdigit():
            start = i
            while i < n and expr[i].isdigit():
                i += 1
            if i < n and expr[i] == ".":
                i += 1
                if i == n or not expr[i].isdigit():
                    raise ValueError(f"Malformed number at position {start}")
                while i < n and expr[i].isdigit():
                    i += 1
            tokens.append(("NUM", expr[start:i]))
            continue

        if ch.isalpha() or ch == "_":
            start = i
            i += 1
            while i < n and (expr[i].isalnum() or expr[i] == "_"):
                i += 1
            tokens.append(("ID", expr[start:i]))
            continue

        if ch in "+-*/%^()":
            tokens.append((ch, ch))
            i += 1
            continue

        raise ValueError(f"Unexpected character {ch!r} at position {i}")

    tokens.append(("EOF", ""))
    return tokens


class _Parser:
    def __init__(self, tokens: list[Token], variables: dict[str, float]) -> None:
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    def current(self) -> Token:
        return self.tokens[self.pos]

    def consume(self, expected_type: Optional[str] = None) -> Token:
        tok = self.tokens[self.pos]
        if expected_type is not None and tok[0] != expected_type:
            raise ValueError(f"Expected {expected_type}, got {tok[0]}")
        self.pos += 1
        return tok

    def parse(self) -> float:
        result = self.parse_expr()
        if self.current()[0] != "EOF":
            raise ValueError(f"Unexpected token {self.current()[1]!r}")
        return float(result)

    def parse_expr(self) -> float:
        left = self.parse_term()
        while self.current()[0] in ("+", "-"):
            op = self.consume()[0]
            right = self.parse_term()
            if op == "+":
                left = left + right
            else:
                left = left - right
        return left

    def parse_term(self) -> float:
        left = self.parse_unary()
        while self.current()[0] in ("*", "/", "%"):
            op = self.consume()[0]
            right = self.parse_unary()
            if op == "*":
                left = left * right
            elif op == "/":
                if right == 0.0:
                    raise ValueError("Division by zero")
                left = left / right
            else:
                if right == 0.0:
                    raise ValueError("Modulo by zero")
                left = left % right
        return left

    def parse_unary(self) -> float:
        negate = False
        while self.current()[0] == "-":
            self.consume("-")
            negate = not negate
        val = self.parse_power()
        return -val if negate else val

    def parse_power(self) -> float:
        base = self.parse_atom()
        if self.current()[0] == "^":
            self.consume("^")
            exponent = self.parse_unary()
            try:
                res = base ** exponent
            except ZeroDivisionError as exc:
                raise ValueError("Zero cannot be raised to a negative power") from exc
            if isinstance(res, complex):
                raise ValueError("Complex result is not supported")
            return float(res)
        return base

    def parse_atom(self) -> float:
        tok_type, tok_val = self.current()

        if tok_type == "NUM":
            self.consume("NUM")
            return float(tok_val)

        if tok_type == "ID":
            self.consume("ID")
            if tok_val not in self.variables:
                raise ValueError(f"Unknown variable: {tok_val}")
            return float(self.variables[tok_val])

        if tok_type == "(":
            self.consume("(")
            val = self.parse_expr()
            if self.current()[0] != ")":
                raise ValueError("Unbalanced parentheses: missing ')'")
            self.consume(")")
            return val

        raise ValueError(f"Unexpected token {tok_val!r}")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")
    tokens = _tokenize(expr)
    var_map = {} if variables is None else variables
    parser = _Parser(tokens, var_map)
    return parser.parse()
