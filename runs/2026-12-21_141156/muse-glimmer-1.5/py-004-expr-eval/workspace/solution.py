def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")

    tokens = _tokenize(expr)

    parser = _Parser(tokens, variables)
    result = parser.parse_expression()
    if parser.peek_type() != "EOF":
        raise ValueError("Unexpected token after expression")
    if isinstance(result, complex):
        raise ValueError("Result is not a real number")
    try:
        return float(result)
    except (ValueError, OverflowError, TypeError):
        raise ValueError("Invalid numeric result") from None


def _tokenize(expr: str):
    tokens = []
    i = 0
    n = len(expr)

    def is_digit(c):
        return '0' <= c <= '9'

    def is_alpha(c):
        return ('a' <= c <= 'z') or ('A' <= c <= 'Z') or c == '_'

    def is_alnum(c):
        return is_alpha(c) or is_digit(c)

    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if is_digit(c):
            start = i
            while i < n and is_digit(expr[i]):
                i += 1
            if i < n and expr[i] == '.':
                i += 1
                while i < n and is_digit(expr[i]):
                    i += 1
            text = expr[start:i]
            try:
                value = float(text)
            except ValueError:
                raise ValueError(f"Invalid number: {text}") from None
            tokens.append(("NUMBER", value))
            continue
        if is_alpha(c):
            start = i
            i += 1
            while i < n and is_alnum(expr[i]):
                i += 1
            tokens.append(("IDENT", expr[start:i]))
            continue
        if c in "+-*/%^":
            tokens.append(("OP", c))
            i += 1
            continue
        if c == '(':
            tokens.append(("LPAREN", c))
            i += 1
            continue
        if c == ')':
            tokens.append(("RPAREN", c))
            i += 1
            continue
        raise ValueError(f"Unexpected character: {c!r}")

    tokens.append(("EOF", None))
    return tokens


class _Parser:
    def __init__(self, tokens, variables):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    def peek_type(self):
        return self.tokens[self.pos][0]

    def peek_value(self):
        return self.tokens[self.pos][1]

    def consume(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def match_op(self, *ops):
        if self.peek_type() == "OP" and self.peek_value() in ops:
            return self.consume()[1]
        return None

    def parse_expression(self):
        value = self.parse_term()
        while True:
            op = self.match_op('+', '-')
            if op is None:
                break
            right = self.parse_term()
            if op == '+':
                value = value + right
            else:
                value = value - right
        return value

    def parse_term(self):
        value = self.parse_unary()
        while True:
            op = self.match_op('*', '/', '%')
            if op is None:
                break
            right = self.parse_unary()
            if op == '*':
                value = value * right
            elif op == '/':
                if right == 0:
                    raise ValueError("Division by zero")
                value = value / right
            else:  # '%'
                if right == 0:
                    raise ValueError("Modulo by zero")
                value = value % right
        return value

    def parse_unary(self):
        if self.match_op('-') is not None:
            return -self.parse_unary()
        return self.parse_power()

    def parse_power(self):
        base = self.parse_primary()
        if self.peek_type() == "OP" and self.peek_value() == '^':
            self.consume()
            exponent = self.parse_unary()
            try:
                result = base ** exponent
            except ZeroDivisionError:
                raise ValueError("Division by zero") from None
            except OverflowError:
                raise ValueError("Numeric overflow") from None
            except ValueError:
                raise ValueError("Invalid exponentiation") from None
            if isinstance(result, complex):
                raise ValueError("Result is not a real number")
            return result
        return base

    def parse_primary(self):
        typ = self.peek_type()
        if typ == "NUMBER":
            return self.consume()[1]
        if typ == "IDENT":
            name = self.consume()[1]
            if name not in self.variables:
                raise ValueError(f"Unknown variable: {name}")
            try:
                return float(self.variables[name])
            except (TypeError, ValueError, OverflowError):
                raise ValueError(f"Invalid value for variable: {name}") from None
        if typ == "LPAREN":
            self.consume()
            value = self.parse_expression()
            if self.peek_type() != "RPAREN":
                raise ValueError("Unbalanced parentheses")
            self.consume()
            return value
        raise ValueError("Unexpected token or end of expression")
