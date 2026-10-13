import re


_TOKEN_RE = re.compile(
    r"\s*(?:(?P<num>\d+(?:\.\d+)?)|(?P<name>[A-Za-z_][A-Za-z0-9_]*)|(?P<op>[-+*/%^()]))"
)


def _tokenize(expr: str) -> list[tuple[str, str]]:
    tokens = []
    pos = 0
    n = len(expr)
    while pos < n:
        m = _TOKEN_RE.match(expr, pos)
        if m is None or m.end() == pos:
            # Either an illegal character or only whitespace remains
            rest = expr[pos:]
            if rest.strip() == "":
                break
            raise ValueError(f"Unexpected character at position {pos}: {rest.lstrip()[0]!r}")
        pos = m.end()
        if m.group("num") is not None:
            tokens.append(("num", m.group("num")))
        elif m.group("name") is not None:
            tokens.append(("name", m.group("name")))
        else:
            tokens.append(("op", m.group("op")))
    return tokens


class _Parser:
    def __init__(self, tokens: list[tuple[str, str]], variables: dict[str, float]):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def next(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("Unexpected end of expression")
        self.pos += 1
        return tok

    def is_op(self, *ops) -> bool:
        tok = self.peek()
        return tok is not None and tok[0] == "op" and tok[1] in ops

    # expr := term (('+'|'-') term)*
    def parse_expr(self) -> float:
        value = self.parse_term()
        while self.is_op("+", "-"):
            op = self.next()[1]
            rhs = self.parse_term()
            value = value + rhs if op == "+" else value - rhs
        return value

    # term := unary (('*'|'/'|'%') unary)*
    def parse_term(self) -> float:
        value = self.parse_unary()
        while self.is_op("*", "/", "%"):
            op = self.next()[1]
            rhs = self.parse_unary()
            if op == "*":
                value = value * rhs
            elif op == "/":
                if rhs == 0:
                    raise ValueError("Division by zero")
                value = value / rhs
            else:
                if rhs == 0:
                    raise ValueError("Modulo by zero")
                value = value % rhs
        return value

    # unary := '-' unary | power
    def parse_unary(self) -> float:
        if self.is_op("-"):
            self.next()
            return -self.parse_unary()
        if self.is_op("+"):
            self.next()
            return self.parse_unary()
        return self.parse_power()

    # power := atom ('^' unary)?   (right-associative; exponent may carry unary minus)
    def parse_power(self) -> float:
        base = self.parse_atom()
        if self.is_op("^"):
            self.next()
            exponent = self.parse_unary()
            try:
                result = base ** exponent
            except ZeroDivisionError:
                raise ValueError("Zero raised to a negative power")
            except OverflowError:
                raise ValueError("Numeric overflow in exponentiation")
            if isinstance(result, complex):
                raise ValueError("Exponentiation produced a non-real result")
            return float(result)
        return base

    # atom := number | name | '(' expr ')'
    def parse_atom(self) -> float:
        tok = self.next()
        kind, text = tok
        if kind == "num":
            return float(text)
        if kind == "name":
            if text not in self.variables:
                raise ValueError(f"Unknown variable: {text}")
            return float(self.variables[text])
        if kind == "op" and text == "(":
            value = self.parse_expr()
            if not self.is_op(")"):
                raise ValueError("Unbalanced parentheses: missing ')'")
            self.next()
            return value
        raise ValueError(f"Unexpected token: {text!r}")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")
    parser = _Parser(tokens, variables or {})
    result = parser.parse_expr()
    if parser.peek() is not None:
        tok = parser.peek()
        if tok[0] == "op" and tok[1] == ")":
            raise ValueError("Unbalanced parentheses: unexpected ')'")
        raise ValueError(f"Unexpected token: {tok[1]!r}")
    return float(result)
