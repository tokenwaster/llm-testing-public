class _Parser:
    def __init__(self, expr: str, variables: dict[str, float] | None):
        self.expr = expr
        self.variables = variables or {}
        self.pos = 0

    def _skip_whitespace(self) -> None:
        while self.pos < len(self.expr) and self.expr[self.pos].isspace():
            self.pos += 1

    def _peek(self) -> str:
        self._skip_whitespace()
        if self.pos >= len(self.expr):
            return ""
        return self.expr[self.pos]

    def parse(self) -> float:
        value = self._expression()
        if self._peek():
            raise ValueError("Malformed syntax")
        return float(value)

    def _expression(self) -> float:
        value = self._term()
        while True:
            op = self._peek()
            if op not in ("+", "-"):
                return value
            self.pos += 1
            rhs = self._term()
            value = value + rhs if op == "+" else value - rhs

    def _term(self) -> float:
        value = self._unary()
        while True:
            op = self._peek()
            if op not in ("*", "/", "%"):
                return value
            self.pos += 1
            rhs = self._unary()
            if op == "*":
                value *= rhs
            elif op == "/":
                if rhs == 0:
                    raise ValueError("Division by zero")
                value /= rhs
            else:
                if rhs == 0:
                    raise ValueError("Modulo by zero")
                value %= rhs

    def _unary(self) -> float:
        if self._peek() == "-":
            self.pos += 1
            return -self._unary()
        return self._power()

    def _power(self) -> float:
        value = self._primary()
        if self._peek() == "^":
            self.pos += 1
            value = value ** self._unary()
        return float(value)

    def _primary(self) -> float:
        char = self._peek()

        if char == "(":
            self.pos += 1
            value = self._expression()
            if self._peek() != ")":
                raise ValueError("Unbalanced parentheses")
            self.pos += 1
            return value

        if char.isdigit():
            start = self.pos
            while self.pos < len(self.expr) and self.expr[self.pos].isdigit():
                self.pos += 1
            if self.pos < len(self.expr) and self.expr[self.pos] == ".":
                self.pos += 1
                decimal_start = self.pos
                while self.pos < len(self.expr) and self.expr[self.pos].isdigit():
                    self.pos += 1
                if decimal_start == self.pos:
                    raise ValueError("Malformed number")
            return float(self.expr[start:self.pos])

        if char.isalpha() or char == "_":
            start = self.pos
            self.pos += 1
            while self.pos < len(self.expr):
                current = self.expr[self.pos]
                if not (current.isalnum() or current == "_"):
                    break
                self.pos += 1
            name = self.expr[start:self.pos]
            if name not in self.variables:
                raise ValueError(f"Unknown variable: {name}")
            return float(self.variables[name])

        raise ValueError("Malformed syntax")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    return _Parser(expr, variables).parse()
