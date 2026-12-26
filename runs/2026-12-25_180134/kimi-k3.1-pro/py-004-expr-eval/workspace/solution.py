import math


class _Parser:
    def __init__(self, text: str, variables: dict[str, float]) -> None:
        self.text = text
        self.variables = variables
        self.pos = 0

    def parse(self) -> float:
        value = self._parse_expression()
        self._skip_whitespace()
        if self.pos != len(self.text):
            raise ValueError(f"unexpected token at position {self.pos}")
        return value

    def _peek(self) -> str:
        if self.pos >= len(self.text):
            return ""
        return self.text[self.pos]

    def _skip_whitespace(self) -> None:
        while self.pos < len(self.text) and self.text[self.pos].isspace():
            self.pos += 1

    @staticmethod
    def _is_digit(char: str) -> bool:
        return len(char) == 1 and "0" <= char <= "9"

    @staticmethod
    def _is_name_start(char: str) -> bool:
        return (
            char == "_"
            or "a" <= char <= "z"
            or "A" <= char <= "Z"
        ) if char else False

    @classmethod
    def _is_name_part(cls, char: str) -> bool:
        return cls._is_name_start(char) or cls._is_digit(char)

    def _parse_expression(self) -> float:
        value = self._parse_term()

        while True:
            self._skip_whitespace()
            operator = self._peek()
            if operator not in ("+", "-"):
                break

            self.pos += 1
            right = self._parse_term()
            if operator == "+":
                value += right
            else:
                value -= right

        return value

    def _parse_term(self) -> float:
        value = self._parse_unary()

        while True:
            self._skip_whitespace()
            operator = self._peek()
            if operator not in ("*", "/", "%"):
                break

            self.pos += 1
            right = self._parse_unary()

            if operator == "*":
                value *= right
            elif operator == "/":
                if right == 0.0:
                    raise ValueError("division by zero")
                value /= right
            else:
                if right == 0.0:
                    raise ValueError("modulo by zero")
                value %= right

        return value

    def _parse_unary(self) -> float:
        self._skip_whitespace()
        if self._peek() == "-":
            self.pos += 1
            return -self._parse_unary()
        return self._parse_power()

    def _parse_power(self) -> float:
        base = self._parse_primary()
        self._skip_whitespace()

        if self._peek() == "^":
            self.pos += 1
            # Parsing the exponent as a unary expression makes exponentiation
            # right-associative and permits expressions such as 2^-3.
            exponent = self._parse_unary()
            return math.pow(base, exponent)

        return base

    def _parse_primary(self) -> float:
        self._skip_whitespace()
        char = self._peek()

        if not char:
            raise ValueError("unexpected end of expression")

        if char == "(":
            self.pos += 1
            value = self._parse_expression()
            self._skip_whitespace()
            if self._peek() != ")":
                raise ValueError("unbalanced parentheses")
            self.pos += 1
            return value

        if self._is_digit(char):
            return self._parse_number()

        if self._is_name_start(char):
            return self._parse_variable()

        raise ValueError(f"unexpected character {char!r} at position {self.pos}")

    def _parse_number(self) -> float:
        start = self.pos

        while self._is_digit(self._peek()):
            self.pos += 1

        if self._peek() == ".":
            self.pos += 1
            fraction_start = self.pos
            while self._is_digit(self._peek()):
                self.pos += 1
            if self.pos == fraction_start:
                raise ValueError("malformed number")

        return float(self.text[start:self.pos])

    def _parse_variable(self) -> float:
        start = self.pos
        self.pos += 1

        while self._is_name_part(self._peek()):
            self.pos += 1

        name = self.text[start:self.pos]
        if name not in self.variables:
            raise ValueError(f"unknown variable: {name}")

        return float(self.variables[name])


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    parser = _Parser(expr, {} if variables is None else variables)
    return float(parser.parse())
