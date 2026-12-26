def _is_ascii_digit(ch: str) -> bool:
    return "0" <= ch <= "9"


def _is_ident_start(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_"


def _is_ident_part(ch: str) -> bool:
    return _is_ident_start(ch) or _is_ascii_digit(ch)


def _tokenize(expr: str) -> list[tuple[str, str | float]]:
    tokens: list[tuple[str, str | float]] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if _is_ascii_digit(ch):
            start = i
            while i < n and _is_ascii_digit(expr[i]):
                i += 1
            if i < n and expr[i] == ".":
                i += 1
                if i >= n or not _is_ascii_digit(expr[i]):
                    raise ValueError(f"Malformed number at position {start}")
                while i < n and _is_ascii_digit(expr[i]):
                    i += 1
            tokens.append(("NUMBER", float(expr[start:i])))
            continue

        if _is_ident_start(ch):
            start = i
            while i < n and _is_ident_part(expr[i]):
                i += 1
            tokens.append(("IDENT", expr[start:i]))
            continue

        if ch in "+-*/%^":
            tokens.append(("OP", ch))
            i += 1
            continue

        if ch == "(":
            tokens.append(("LPAREN", ch))
            i += 1
            continue

        if ch == ")":
            tokens.append(("RPAREN", ch))
            i += 1
            continue

        raise ValueError(f"Unexpected character {ch!r} at position {i}")

    return tokens


class _Parser:
    def __init__(
        self,
        tokens: list[tuple[str, str | float]],
        variables: dict[str, float],
    ) -> None:
        self.tokens = tokens
        self.variables = variables
        self.pos = 0

    def peek(self) -> tuple[str, str | float] | None:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self) -> tuple[str, str | float]:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse(self) -> float:
        if not self.tokens:
            raise ValueError("Empty expression")
        result = self.parse_expr()
        if self.pos < len(self.tokens):
            raise ValueError(f"Unexpected token: {self.tokens[self.pos][1]!r}")
        return float(result)

    def parse_expr(self) -> float:
        left = self.parse_term()
        while True:
            tok = self.peek()
            if tok is not None and tok[0] == "OP" and tok[1] in ("+", "-"):
                op = self.consume()[1]
                right = self.parse_term()
                if op == "+":
                    left = left + right
                else:
                    left = left - right
            else:
                break
        return left

    def parse_term(self) -> float:
        left = self.parse_unary()
        while True:
            tok = self.peek()
            if tok is not None and tok[0] == "OP" and tok[1] in ("*", "/", "%"):
                op = self.consume()[1]
                right = self.parse_unary()
                if op == "*":
                    left = left * right
                elif op == "/":
                    if right == 0:
                        raise ValueError("Division by zero")
                    left = left / right
                else:
                    if right == 0:
                        raise ValueError("Modulo by zero")
                    left = left % right
            else:
                break
        return left

    def parse_unary(self) -> float:
        tok = self.peek()
        if tok is not None and tok[0] == "OP" and tok[1] == "-":
            self.consume()
            return -self.parse_unary()
        return self.parse_power()

    def parse_power(self) -> float:
        base = self.parse_primary()
        tok = self.peek()
        if tok is not None and tok[0] == "OP" and tok[1] == "^":
            self.consume()
            exponent = self.parse_unary()
            try:
                result = base ** exponent
            except ZeroDivisionError as exc:
                raise ValueError("Division by zero in exponentiation") from exc
            if isinstance(result, complex):
                raise ValueError("Exponentiation produced a complex result")
            return float(result)
        return base

    def parse_primary(self) -> float:
        tok = self.peek()
        if tok is None:
            raise ValueError("Unexpected end of expression")

        kind, value = tok

        if kind == "NUMBER":
            self.consume()
            return float(value)

        if kind == "IDENT":
            self.consume()
            if value not in self.variables:
                raise ValueError(f"Unknown variable: {value}")
            return float(self.variables[value])

        if kind == "LPAREN":
            self.consume()
            result = self.parse_expr()
            closing = self.peek()
            if closing is None or closing[0] != "RPAREN":
                raise ValueError("Unbalanced parentheses: missing ')'")
            self.consume()
            return result

        raise ValueError(f"Unexpected token: {value!r}")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    tokens = _tokenize(expr)
    parser = _Parser(tokens, {} if variables is None else variables)
    return parser.parse()
