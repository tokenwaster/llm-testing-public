def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    tokens = tokenize(expr)
    parser = Parser(tokens, variables or {})
    return parser.parse()


class Token:
    __slots__ = ('type', 'value')

    def __init__(self, type_, value):
        self.type = type_
        self.value = value

    def __repr__(self):
        return f"Token({self.type}, {self.value!r})"


def tokenize(expr):
    tokens = []
    i = 0
    while i < len(expr):
        ch = expr[i]
        if ch == ' ':
            i += 1
            continue
        if ch == '(':
            tokens.append(Token('LPAREN', '('))
            i += 1
        elif ch == ')':
            tokens.append(Token('RPAREN', ')'))
            i += 1
        elif ch in '+-*/%^':
            tokens.append(Token(ch, ch))
            i += 1
        elif ch.isdigit():
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            if j < len(expr) and expr[j] == '.':
                j += 1
                while j < len(expr) and expr[j].isdigit():
                    j += 1
            num_str = expr[i:j]
            tokens.append(Token('NUMBER', float(num_str)))
            i = j
        elif ch.isalpha() or ch == '_':
            j = i
            while j < len(expr) and (expr[j].isalnum() or expr[j] == '_'):
                j += 1
            tokens.append(Token('VARIABLE', expr[i:j]))
            i = j
        else:
            raise ValueError(f"Unexpected character: {ch!r}")
    return tokens


class Parser:
    def __init__(self, tokens, variables):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected_type=None):
        token = self.peek()
        if token is None:
            raise ValueError("Unexpected end of expression")
        if expected_type and token.type != expected_type:
            raise ValueError(f"Expected {expected_type}, got {token.type}")
        self.pos += 1
        return token

    def parse(self):
        result = self.parse_additive()
        if self.pos < len(self.tokens):
            raise ValueError("Unexpected token after expression")
        return result

    def parse_additive(self):
        left = self.parse_multiplicative()
        while self.peek() and self.peek().type in ('PLUS', 'MINUS'):
            op = self.consume()
            right = self.parse_multiplicative()
            if op.type == 'PLUS':
                left = left + right
            else:
                left = left - right
        return left

    def parse_multiplicative(self):
        left = self.parse_power()
        while self.peek() and self.peek().type in ('STAR', 'SLASH', 'PERCENT'):
            op = self.consume()
            right = self.parse_power()
            if op.type == 'STAR':
                left = left * right
            elif op.type == 'SLASH':
                if right == 0:
                    raise ValueError("Division by zero")
                left = left / right
            else:
                if right == 0:
                    raise ValueError("Modulo by zero")
                left = left % right
        return left

    def parse_power(self):
        base = self.parse_unary()
        if self.peek() and self.peek().type == 'CARET':
            self.consume()
            exponent = self.parse_power()  # right-associative
            return base ** exponent
        return base

    def parse_unary(self):
        if self.peek() and self.peek().type == 'MINUS':
            self.consume()
            operand = self.parse_unary()
            return -operand
        return self.parse_primary()

    def parse_primary(self):
        token = self.peek()
        if token is None:
            raise ValueError("Unexpected end of expression")
        if token.type == 'NUMBER':
            self.consume()
            return token.value
        elif token.type == 'VARIABLE':
            self.consume()
            name = token.value
            if name not in self.variables:
                raise ValueError(f"Unknown variable: {name}")
            return self.variables[name]
        elif token.type == 'LPAREN':
            self.consume()
            result = self.parse_additive()
            self.consume('RPAREN')
            return result
        else:
            raise ValueError(f"Unexpected token: {token.type}")
