def tokenize(s):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
        elif '0' <= c <= '9':
            j = i
            while j < n and '0' <= s[j] <= '9':
                j += 1
            if j < n and s[j] == '.':
                j += 1
                while j < n and '0' <= s[j] <= '9':
                    j += 1
            tokens.append(('NUMBER', s[i:j]))
            i = j
        elif ('a' <= c <= 'z') or ('A' <= c <= 'Z') or c == '_':
            j = i
            while j < n and (('a' <= s[j] <= 'z') or ('A' <= s[j] <= 'Z') or ('0' <= s[j] <= '9') or s[j] == '_'):
                j += 1
            tokens.append(('VAR', s[i:j]))
            i = j
        elif c in '+-*/%^()':
            tokens.append((c, c))
            i += 1
        else:
            raise ValueError(f"malformed syntax at position {i}")
    tokens.append(('EOF', None))
    return tokens


class ExprParser:
    def __init__(self, tokens, variables):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables or {}

    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def run(self):
        result = self.parse_expr()
        if self.peek()[0] != 'EOF':
            raise ValueError("unexpected trailing tokens")
        return result

    def parse_expr(self):
        left = self.parse_term()
        while self.peek()[0] in ('+', '-'):
            op = self.advance()[0]
            right = self.parse_term()
            left = left + right if op == '+' else left - right
        return left

    def parse_term(self):
        left = self.parse_power()
        while self.peek()[0] in ('*', '/', '%'):
            op = self.advance()[0]
            right = self.parse_power()
            if op == '*':
                left = left * right
            elif op == '/':
                if right == 0:
                    raise ValueError("division by zero")
                left = left / right
            else:
                if right == 0:
                    raise ValueError("modulo by zero")
                left = left % right
        return left

    def parse_power(self):
        left = self.parse_unary()
        if self.peek()[0] == '^':
            self.advance()
            right = self.parse_power()
            return left ** right
        return left

    def parse_unary(self):
        if self.peek()[0] in ('-', '+'):
            op = self.advance()[0]
            operand = self.parse_unary()
            return -operand if op == '-' else operand
        return self.parse_primary()

    def parse_primary(self):
        tok = self.peek()
        if tok[0] == 'NUMBER':
            self.advance()
            return float(tok[1])
        if tok[0] == 'VAR':
            self.advance()
            name = tok[1]
            if name not in self.variables:
                raise ValueError(f"unknown variable '{name}'")
            return float(self.variables[name])
        if tok[0] == '(':
            self.advance()
            result = self.parse_expr()
            if self.peek()[0] != ')':
                raise ValueError("expected ')'")
            self.advance()
            return result
        raise ValueError(f"unexpected token {tok[0]}")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    tokens = tokenize(expr)
    parser = ExprParser(tokens, variables)
    return parser.run()
