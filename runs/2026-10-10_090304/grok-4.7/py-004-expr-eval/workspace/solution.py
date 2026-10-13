def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("malformed syntax")
    if variables is None:
        variables = {}
    return float(_Parser(expr, variables).parse())


class _Parser:
    def __init__(self, text: str, variables: dict[str, float]) -> None:
        self.text = text
        self.n = len(text)
        self.i = 0
        self.variables = variables

    def parse(self) -> float:
        self._skip_ws()
        if self.i >= self.n:
            raise ValueError("malformed syntax")
        value = self._parse_expr()
        self._skip_ws()
        if self.i < self.n:
            raise ValueError("malformed syntax")
        return value

    def _skip_ws(self) -> None:
        text = self.text
        n = self.n
        i = self.i
        while i < n and text[i].isspace():
            i += 1
        self.i = i

    def _peek(self) -> str | None:
        self._skip_ws()
        if self.i >= self.n:
            return None
        return self.text[self.i]

    def _parse_expr(self) -> float:
        left = self._parse_term()
        while True:
            op = self._peek()
            if op not in ("+", "-"):
                break
            self.i += 1
            right = self._parse_term()
            left = left + right if op == "+" else left - right
        return left

    def _parse_term(self) -> float:
        left = self._parse_unary()
        while True:
            op = self._peek()
            if op not in ("*", "/", "%"):
                break
            self.i += 1
            right = self._parse_unary()
            if op == "*":
                left = left * right
            elif op == "/":
                if right == 0.0:
                    raise ValueError("division by zero")
                left = left / right
            else:
                if right == 0.0:
                    raise ValueError("division by zero")
                left = left % right
        return left

    def _parse_unary(self) -> float:
        # Unary minus binds tighter than * / % + - and looser than ^.
        if self._peek() == "-":
            self.i += 1
            return -self._parse_unary()
        return self._parse_power()

    def _parse_power(self) -> float:
        base = self._parse_primary()
        if self._peek() != "^":
            return base
        self.i += 1
        # Right-associative. The exponent is a unary expression so 2^-3
        # works, while -2^2 is parsed as -(2^2) by the caller.
        exponent = self._parse_unary()
        try:
            result = base ** exponent
        except ZeroDivisionError:
            raise ValueError("division by zero") from None
        except OverflowError:
            raise ValueError("malformed syntax") from None
        if isinstance(result, complex):
            raise ValueError("malformed syntax")
        return float(result)

    def _parse_primary(self) -> float:
        ch = self._peek()
        if ch is None:
            raise ValueError("malformed syntax")
        if ch == "(":
            self.i += 1
            value = self._parse_expr()
            if self._peek() != ")":
                raise ValueError("unbalanced parentheses")
            self.i += 1
            return value
        if "0" <= ch <= "9":
            return self._parse_number()
        if _is_ident_start(ch):
            return self._parse_variable()
        raise ValueError("malformed syntax")

    def _parse_number(self) -> float:
        text = self.text
        n = self.n
        start = self.i
        i = self.i
        while i < n and "0" <= text[i] <= "9":
            i += 1
        if i < n and text[i] == "." and i + 1 < n and "0" <= text[i + 1] <= "9":
            i += 1
            while i < n and "0" <= text[i] <= "9":
                i += 1
        self.i = i
        return float(text[start:i])

    def _parse_variable(self) -> float:
        text = self.text
        n = self.n
        start = self.i
        i = self.i + 1
        while i < n and _is_ident_cont(text[i]):
            i += 1
        self.i = i
        name = text[start:i]
        if name not in self.variables:
            raise ValueError("unknown variable")
        try:
            return float(self.variables[name])
        except (TypeError, ValueError):
            raise ValueError("unknown variable") from None


def _is_ident_start(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z") or ch == "_"


def _is_ident_cont(ch: str) -> bool:
    return _is_ident_start(ch) or ("0" <= ch <= "9")
