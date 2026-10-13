from __future__ import annotations


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    """Evaluate an arithmetic expression without using eval/exec/ast/parsing libs."""
    if variables is None:
        variables = {}
    tokens = _tokenize(expr)
    parser = _Parser(tokens, variables)
    result = parser.parse_expression()
    if parser.pos != len(parser.tokens):
        raise ValueError("Unexpected trailing tokens in expression")
    return float(result)


def _tokenize(s: str):
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c.isspace():
            i += 1
            continue
        # Number (integer or decimal; a leading dot is tolerated).
        if c.isdigit() or (c == '.' and i + 1 < n and s[i + 1].isdigit()):
            j = i
            seen_dot = False
            while j < n and (s[j].isdigit() or s[j] == '.'):
                if s[j] == '.':
                    if seen_dot:
                        raise ValueError("Malformed number")
                    seen_dot = True
                j += 1
            tokens.append(('NUMBER', float(s[i:j])))
            i = j
            continue
        # Identifier: [a-zA-Z_][a-zA-Z0-9_]*
        if c.isalpha() or c == '_':
            j = i
            while j < n and (s[j].isalnum() or s[j] == '_'):
                j += 1
            tokens.append(('NAME', s[i:j]))
            i = j
            continue
        # Operators / parentheses.
        if c in '+-*/%^()':
            tokens.append(('OP', c))
            i += 1
            continue
        raise ValueError(f"Unexpected character {c!r} at position {i}")
    return tokens


class _Parser:
    def __init__(self, tokens, variables):
        self.tokens = tokens
        self.variables = variables
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return ('EOF', None)

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    # expr := term (('+' | '-') term)*
    def parse_expression(self):
        value = self.parse_term()
        while True:
            tok = self.peek()
            if tok[0] == 'OP' and tok[1] in ('+', '-'):
                op = tok[1]
                self.advance()
                rhs = self.parse_term()
                value = value + rhs if op == '+' else value - rhs
            else:
                break
        return value

    # term := unary (('*' | '/' | '%') unary)*
    def parse_term(self):
        value = self.parse_unary()
        while True:
            tok = self.peek()
            if tok[0] == 'OP' and tok[1] in ('*', '/', '%'):
                op = tok[1]
                self.advance()
                rhs = self.parse_unary()
                if op == '*':
                    value = value * rhs
                elif op == '/':
                    if rhs == 0:
                        raise ValueError("Division by zero")
                    value = value / rhs
                else:
                    if rhs == 0:
                        raise ValueError("Modulo by zero")
                    value = value % rhs
            else:
                break
        return value

    # unary := ('-' | '+') unary | power   (binds looser than '^')
    def parse_unary(self):
        tok = self.peek()
        if tok[0] == 'OP' and tok[1] in ('-', '+'):
            op = tok[1]
            self.advance()
            operand = self.parse_unary()
            return -operand if op == '-' else +operand
        return self.parse_power()

    # power := primary ('^' unary)?   (right-associative)
    def parse_power(self):
        base = self.parse_primary()
        tok = self.peek()
        if tok[0] == 'OP' and tok[1] == '^':
            self.advance()
            exponent = self.parse_unary()  # right-assoc; permits unary minus
            if base == 0 and exponent < 0:
                raise ValueError("Division by zero")
            try:
                result = base ** exponent
            except OverflowError:
                raise ValueError("Result out of range")
            if isinstance(result, complex):
                raise ValueError("Non-real (complex) result")
            return float(result)
        return base

    # primary := number | variable | '(' expr ')'
    def parse_primary(self):
        tok = self.peek()
        if tok[0] == 'NUMBER':
            self.advance()
            return tok[1]
        if tok[0] == 'NAME':
            self.advance()
            name = tok[1]
            if name not in self.variables:
                raise ValueError(f"Unknown variable: {name}")
            return float(self.variables[name])
        if tok[0] == 'OP' and tok[1] == '(':
            self.advance()
            value = self.parse_expression()
            close = self.peek()
            if close[0] == 'OP' and close[1] == ')':
                self.advance()
                return value
            raise ValueError("Missing closing parenthesis")
        raise ValueError("Unexpected token: expected number, variable, or '('")
