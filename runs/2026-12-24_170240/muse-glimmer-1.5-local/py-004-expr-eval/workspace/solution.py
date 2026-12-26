class _Parser:
    def __init__(self, text: str, variables: dict[str, float] | None) -> None:
        self._text = text
        self._n = len(text)
        self._pos = 0
        self._variables = variables if variables is not None else {}

    def parse(self) -> float:
        self._skip_whitespace()
        if self._pos >= self._n:
            raise ValueError("Empty expression")
        result = self._parse_expression()
        self._skip_whitespace()
        if self._pos != self._n:
            raise ValueError("Unexpected trailing characters")
        return float(result)

    def _skip_whitespace(self) -> None:
        while self._pos < self._n and self._text[self._pos].isspace():
            self._pos += 1

    def _peek(self) -> str:
        return self._text[self._pos] if self._pos < self._n else ""

    def _parse_expression(self) -> float:
        left = self._parse_term()
        while True:
            self._skip_whitespace()
            op = self._peek()
            if op == "+" or op == "-":
                self._pos += 1
                right = self._parse_term()
                if op == "+":
                    left = left + right
                else:
                    left = left - right
            else:
                break
        return float(left)

    def _parse_term(self) -> float:
        left = self._parse_unary()
        while True:
            self._skip_whitespace()
            op = self._peek()
            if op == "*" or op == "/" or op == "%":
                self._pos += 1
                right = self._parse_unary()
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
            else:
                break
        return float(left)

    def _parse_unary(self) -> float:
        self._skip_whitespace()
        if self._peek() == "-":
            self._pos += 1
            operand = self._parse_unary()
            return -operand
        return self._parse_power()

    def _parse_power(self) -> float:
        base = self._parse_primary()
        self._skip_whitespace()
        if self._peek() == "^":
            self._pos += 1
            exponent = self._parse_unary()
            try:
                result = base ** exponent
            except (OverflowError, ZeroDivisionError, ValueError, TypeError):
                raise ValueError("Invalid exponentiation") from None
            if isinstance(result, complex):
                raise ValueError("Invalid exponentiation")
            return float(result)
        return base

    def _parse_primary(self) -> float:
        self._skip_whitespace()
        if self._pos >= self._n:
            raise ValueError("Unexpected end of expression")
        ch = self._text[self._pos]
        if ch == "(":
            self._pos += 1
            value = self._parse_expression()
            self._skip_whitespace()
            if self._pos >= self._n or self._text[self._pos] != ")":
                raise ValueError("Unbalanced parentheses")
            self._pos += 1
            return float(value)
        if "0" <= ch <= "9":
            return self._parse_number()
        if ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_":
            return self._parse_variable()
        raise ValueError(f"Unexpected character: {ch!r}")

    def _parse_number(self) -> float:
        start = self._pos
        while self._pos < self._n and "0" <= self._text[self._pos] <= "9":
            self._pos += 1
        if (
            self._pos < self._n
            and self._text[self._pos] == "."
            and self._pos + 1 < self._n
            and "0" <= self._text[self._pos + 1] <= "9"
        ):
            self._pos += 1
            while self._pos < self._n and "0" <= self._text[self._pos] <= "9":
                self._pos += 1
        text = self._text[start:self._pos]
        try:
            return float(text)
        except ValueError:
            raise ValueError(f"Invalid number: {text!r}") from None

    def _parse_variable(self) -> float:
        start = self._pos
        while self._pos < self._n:
            ch = self._text[self._pos]
            if (
                ("a" <= ch <= "z")
                or ("A" <= ch <= "Z")
                or ("0" <= ch <= "9")
                or ch == "_"
            ):
                self._pos += 1
            else:
                break
        name = self._text[start:self._pos]
        if name not in self._variables:
            raise ValueError(f"Unknown variable: {name!r}")
        try:
            return float(self._variables[name])
        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"Invalid value for variable: {name!r}") from None


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")
    parser = _Parser(expr, variables)
    return float(parser.parse())
