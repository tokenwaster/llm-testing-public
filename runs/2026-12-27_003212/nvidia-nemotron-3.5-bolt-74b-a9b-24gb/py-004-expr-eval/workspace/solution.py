from __future__ import annotations

def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}
    parser = _Parser(expr, variables)
    value = parser._parse_expression()
    parser._skip_ws()
    if parser.pos != len(parser.expr):
        raise ValueError("malformed syntax")
    return float(value)


class _Parser:
    def __init__(self, expr: str, variables: dict[str, float]):
        self.expr = expr
        self.variables = variables
        self.pos = 0

    def _skip_ws(self) -> None:
        while self.pos < len(self.expr) and self.expr[self.pos].isspace():
            self.pos += 1

    # expression -> term (('+' | '-') term)*
    def _parse_expression(self) -> float:
        value = self._parse_term()
        while True:
            self._skip_ws()
            if self.pos < len(self.expr) and self.expr[self.pos] in "+-":
                op = self.expr[self.pos]
                self.pos += 1
                rhs = self._parse_term()
                value = value + rhs if op == "+" else value - rhs
            else:
                break
        return value

    # term -> factor (('*' | '/' | '%') factor)*
    def _parse_term(self) -> float:
        value = self._parse_factor()
        while True:
            self._skip_ws()
            if self.pos < len(self.expr) and self.expr[self.pos] in "*/%":
                op = self.expr[self.pos]
                self.pos += 1
                rhs = self._parse_factor()
                if op == "*":
                    value = value * rhs
                elif op == "/":
                    if rhs == 0:
                        raise ValueError("division by zero")
                    value = value / rhs
                else:
                    if rhs == 0:
                        raise ValueError("modulo by zero")
                    value = value % rhs
            else:
                break
        return value

    # factor -> unary
    def _parse_factor(self) -> float:
        return self._parse_unary()

    # unary -> ('-') unary | power   (unary minus binds looser than ^)
    def _parse_unary(self) -> float:
        self._skip_ws()
        if self.pos < len(self.expr) and self.expr[self.pos] == "-":
            self.pos += 1
            value = self._parse_unary()
            return -value
        return self._parse_power()

    # power -> atom ('^' power)?    (^ is right-associative)
    def _parse_power(self) -> float:
        base = self._parse_atom()
        self._skip_ws()
        if self.pos < len(self.expr) and self.expr[self.pos] == "^":
            self.pos += 1
            exp = self._parse_power()
            try:
                return base ** exp
            except ZeroDivisionError:
                raise ValueError("division by zero")
        return base

    # atom -> number | variable | '(' expression ')'
    def _parse_atom(self) -> float:
        self._skip_ws()
        if self.pos >= len(self.expr):
            raise ValueError("malformed syntax")
        ch = self.expr[self.pos]
        if ch.isdigit():
            return self._parse_number()
        if ch.isalpha() or ch == "_":
            return self._parse_identifier()
        if ch == "(":
            self.pos += 1
            value = self._parse_expression()
            self._skip_ws()
            if self.pos >= len(self.expr) or self.expr[self.pos] != ")":
                raise ValueError("unbalanced parentheses")
            self.pos += 1
            return value
        raise ValueError("malformed syntax")

    def _parse_number(self) -> float:
        start = self.pos
        while self.pos < len(self.expr) and self.expr[self.pos].isdigit():
            self.pos += 1
        if self.pos < len(self.expr) and self.expr[self.pos] == ".":
            self.pos += 1
            if self.pos >= len(self.expr) or not self.expr[self.pos].isdigit():
                raise ValueError("malformed syntax")
            while self.pos < len(self.expr) and self.expr[self.pos].isdigit():
                self.pos += 1
        if start == self.pos:
            raise ValueError("malformed syntax")
        return float(self.expr[start:self.pos])

    def _parse_identifier(self) -> float:
        start = self.pos
        if self.pos >= len(self.expr) or not (self.expr[self.pos].isalpha() or self.expr[self.pos] == "_"):
            raise ValueError("malformed syntax")
        self.pos += 1
        while self.pos < len(self.expr) and (self.expr[self.pos].isalnum() or self.expr[self.pos] == "_"):
            self.pos += 1
        name = self.expr[start:self.pos]
        if name not in self.variables:
            raise ValueError(f"unknown variable: {name}")
        return float(self.variables[name])
