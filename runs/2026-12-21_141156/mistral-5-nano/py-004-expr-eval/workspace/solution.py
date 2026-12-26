def _is_digit(char: str) -> bool:
    return "0" <= char <= "9"


def _is_identifier_start(char: str) -> bool:
    return char == "_" or "a" <= char <= "z" or "A" <= char <= "Z"


def _is_identifier_part(char: str) -> bool:
    return _is_identifier_start(char) or _is_digit(char)


class _Parser:
    def __init__(self, text: str, variables: dict[str, float] | None) -> None:
        self.text = text
        self.variables = variables
        self.pos = 0

    def _skip_whitespace(self) -> None:
        while self.pos < len(self.text) and self.text[self.pos].isspace():
            self.pos += 1

    def parse(self) -> float:
        value = self._parse_expression()
        self._skip_whitespace()
        if self.pos != len(self.text):
            raise ValueError("unexpected trailing input")
        return float(value)

    def _parse_expression(self) -> float:
        value = self._parse_term()
        while True:
            self._skip_whitespace()
            if self.pos >= len(self.text) or self.text[self.pos] not in "+-":
                return value
            operator = self.text[self.pos]
            self.pos += 1
            right = self._parse_term()
            if operator == "+":
                value += right
            else:
                value -= right

    def _parse_term(self) -> float:
        value = self._parse_unary()
        while True:
            self._skip_whitespace()
            if self.pos >= len(self.text) or self.text[self.pos] not in "*/%":
                return value
            operator = self.text[self.pos]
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

    def _parse_unary(self) -> float:
        self._skip_whitespace()
        if self.pos < len(self.text) and self.text[self.pos] == "-":
            self.pos += 1
            return -self._parse_unary()
        return self._parse_power()

    def _parse_power(self) -> float:
        base = self._parse_primary()
        self._skip_whitespace()
        if self.pos >= len(self.text) or self.text[self.pos] != "^":
            return base

        self.pos += 1
        exponent = self._parse_unary()
        try:
            return float(base ** exponent)
        except (ArithmeticError, TypeError, ValueError) as exc:
            raise ValueError("invalid exponentiation") from exc

    def _parse_primary(self) -> float:
        self._skip_whitespace()
        if self.pos >= len(self.text):
            raise ValueError("expected a number, variable, or parenthesized expression")

        char = self.text[self.pos]

        if char == "(":
            self.pos += 1
            value = self._parse_expression()
            self._skip_whitespace()
            if self.pos >= len(self.text) or self.text[self.pos] != ")":
                raise ValueError("unbalanced parentheses")
            self.pos += 1
            return value

        if _is_digit(char):
            return self._parse_number()

        if _is_identifier_start(char):
            return self._parse_variable()

        raise ValueError("malformed expression")

    def _parse_number(self) -> float:
        start = self.pos
        while self.pos < len(self.text) and _is_digit(self.text[self.pos]):
            self.pos += 1

        if self.pos < len(self.text) and self.text[self.pos] == ".":
            self.pos += 1
            fraction_start = self.pos
            while self.pos < len(self.text) and _is_digit(self.text[self.pos]):
                self.pos += 1
            if self.pos == fraction_start:
                raise ValueError("malformed decimal number")

        try:
            return float(self.text[start:self.pos])
        except (ValueError, OverflowError) as exc:
            raise ValueError("malformed number") from exc

    def _parse_variable(self) -> float:
        start = self.pos
        self.pos += 1
        while self.pos < len(self.text) and _is_identifier_part(self.text[self.pos]):
            self.pos += 1

        name = self.text[start:self.pos]
        if self.variables is None or name not in self.variables:
            raise ValueError(f"unknown variable: {name}")

        try:
            return float(self.variables[name])
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"invalid value for variable: {name}") from exc


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")

    try:
        return _Parser(expr, variables).parse()
    except ValueError:
        raise
    except (ArithmeticError, TypeError) as exc:
        raise ValueError("invalid expression") from exc
