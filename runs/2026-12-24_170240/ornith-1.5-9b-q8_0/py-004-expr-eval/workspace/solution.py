class _Token:
    __slots__ = ("kind", "value")

    def __init__(self, kind, value):
        self.kind = kind
        self.value = value


def _tokenize(s):
    """Convert the input string into a flat list of tokens terminated by EOF."""
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
            continue
        if c.isdigit() or c == ".":
            j = i
            seen_dot = False
            while j < n and (s[j].isdigit() or s[j] == "."):
                if s[j] == ".":
                    if seen_dot:
                        break  # multiple dots -> malformed, handled by parser
                    seen_dot = True
                j += 1
            text = s[i:j]
            if seen_dot:
                tokens.append(_Token("NUMBER", float(text)))
            else:
                tokens.append(_Token("NUMBER", int(text)))
            i = j
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (s[j].isalnum() or s[j] == "_"):
                j += 1
            tokens.append(_Token("NAME", s[i:j]))
            i = j
            continue
        if c in "+-*/%^()":
            tokens.append(_Token(c, c))
            i += 1
            continue
        raise ValueError(f"Invalid character in expression: {c!r}")
    tokens.append(_Token("EOF", None))
    return tokens


class _Parser:
    """Recursive-descent parser for the supported grammar.

        expr    := term (('+' | '-') term)*
        term    := unary (('*' | '/' | '%') unary)*
        unary   := ('-' | '+') unary | power
        power   := primary ('^' unary)?          # right-associative
        primary := NUMBER | NAME | '(' expr ')'
    """

    def __init__(self, tokens, variables):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    def _peek(self):
        return self.tokens[self.pos]

    def _advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def _parse(self):
        value = self._expr()
        if self._peek().kind != "EOF":
            raise ValueError("Unexpected trailing tokens in expression")
        return value

    def _expr(self):
        value = self._term()
        while self._peek().kind in ("+", "-"):
            op = self._advance().kind
            rhs = self._term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def _term(self):
        value = self._unary()
        while self._peek().kind in ("*", "/", "%"):
            op = self._advance().kind
            rhs = self._unary()
            if op == "*":
                value = value * rhs
            elif op == "/":
                if rhs == 0:
                    raise ValueError("Division by zero")
                value = value / rhs
            else:  # modulo
                if rhs == 0:
                    raise ValueError("Modulo by zero")
                value = value % rhs
        return value

    def _unary(self):
        if self._peek().kind in ("-", "+"):
            op = self._advance().kind
            operand = self._unary()
            return -operand if op == "-" else operand
        return self._power()

    def _power(self):
        base = self._primary()
        if self._peek().kind == "^":
            self._advance()
            return base ** self._unary()  # right-associative
        return base

    def _primary(self):
        tok = self._peek()
        if tok.kind == "NUMBER":
            self._advance()
            return tok.value
        if tok.kind == "(":
            self._advance()
            value = self._expr()
            if self._peek().kind != ")":
                raise ValueError("Missing closing parenthesis")
            self._advance()
            return value
        if tok.kind == "NAME":
            self._advance()
            if self.variables is None or tok.value not in self.variables:
                raise ValueError(f"Unknown variable: {tok.value!r}")
            return self.variables[tok.value]
        raise ValueError(f"Unexpected token in expression: {tok.kind!r}")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if expr is None:
        raise ValueError("Expression is None")
    tokens = _tokenize(expr)
    parser = _Parser(tokens, variables)
    return float(parser._parse())
