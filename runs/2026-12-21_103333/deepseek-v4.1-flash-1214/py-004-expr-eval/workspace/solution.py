from __future__ import annotations


class _Parser:
    def __init__(self, expr: str, variables: dict[str, float] | None):
        self.tokens = self._tokenize(expr)
        self.pos = 0
        self.variables = variables if variables is not None else {}

    @staticmethod
    def _tokenize(expr: str):
        tokens = []
        i = 0
        n = len(expr)

        while i < n:
            c = expr[i]

            if c.isspace():
                i += 1
                continue

            if "0" <= c <= "9":
                start = i
                while i < n and "0" <= expr[i] <= "9":
                    i += 1

                if i < n and expr[i] == ".":
                    i += 1
                    if i >= n or not ("0" <= expr[i] <= "9"):
                        raise ValueError("Malformed number")
                    while i < n and "0" <= expr[i] <= "9":
                        i += 1

                tokens.append(("num", float(expr[start:i])))
                continue

            if (
                ("a" <= c <= "z")
                or ("A" <= c <= "Z")
                or c == "_"
            ):
                start = i
                i += 1
                while i < n:
                    d = expr[i]
                    if (
                        ("a" <= d <= "z")
                        or ("A" <= d <= "Z")
                        or ("0" <= d <= "9")
                        or d == "_"
                    ):
                        i += 1
                    else:
                        break
                tokens.append(("name", expr[start:i]))
                continue

            if c in "+-*/%^()":
                tokens.append(("sym", c))
                i += 1
                continue

            raise ValueError(f"Unexpected character: {c!r}")

        tokens.append(("eof", None))
        return tokens

    def _peek(self):
        return self.tokens[self.pos]

    def _advance(self):
        token = self.tokens[self.pos]
        self.pos += 1
        return token

    def parse(self) -> float:
        value = self._parse_expr()
        kind, _ = self._peek()
        if kind != "eof":
            raise ValueError("Malformed expression")
        return float(value)

    def _parse_expr(self) -> float:
        value = self._parse_term()

        while True:
            kind, op = self._peek()
            if kind == "sym" and op in ("+", "-"):
                self._advance()
                right = self._parse_term()
                if op == "+":
                    value = value + right
                else:
                    value = value - right
            else:
                break

        return value

    def _parse_term(self) -> float:
        value = self._parse_unary()

        while True:
            kind, op = self._peek()
            if kind == "sym" and op in ("*", "/", "%"):
                self._advance()
                right = self._parse_unary()

                if op == "*":
                    value = value * right
                elif op == "/":
                    if right == 0:
                        raise ValueError("Division by zero")
                    value = value / right
                else:
                    if right == 0:
                        raise ValueError("Modulo by zero")
                    value = value % right
            else:
                break

        return value

    def _parse_unary(self) -> float:
        kind, op = self._peek()

        if kind == "sym" and op == "-":
            self._advance()
            return -self._parse_unary()

        return self._parse_power()

    def _parse_power(self) -> float:
        value = self._parse_primary()
        kind, op = self._peek()

        if kind == "sym" and op == "^":
            self._advance()
            exponent = self._parse_unary()

            try:
                value = value ** exponent
            except ZeroDivisionError as exc:
                raise ValueError("Division by zero") from exc

            if isinstance(value, complex):
                raise ValueError("Invalid exponentiation")

            value = float(value)

        return value

    def _parse_primary(self) -> float:
        kind, value = self._peek()

        if kind == "num":
            self._advance()
            return value

        if kind == "name":
            self._advance()
            if value not in self.variables:
                raise ValueError(f"Unknown variable: {value}")
            return float(self.variables[value])

        if kind == "sym" and value == "(":
            self._advance()
            result = self._parse_expr()
            kind, closing = self._peek()
            if not (kind == "sym" and closing == ")"):
                raise ValueError("Unbalanced parentheses")
            self._advance()
            return result

        raise ValueError("Malformed expression")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    return _Parser(expr, variables).parse()
