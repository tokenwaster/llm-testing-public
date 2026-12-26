from __future__ import annotations

def _is_digit(c):
    return '0' <= c <= '9'

def _is_ident_start(c):
    return c == '_' or ('a' <= c <= 'z') or ('A' <= c <= 'Z')

def _is_ident_char(c):
    return _is_ident_start(c) or _is_digit(c)

def _tokenize(s):
    tokens = []
    i = 0
    n = len(s)

    while i < n:
        c = s[i]

        if c.isspace():
            i += 1
            continue

        if _is_digit(c):
            start = i
            while i < n and _is_digit(s[i]):
                i += 1

            if i < n and s[i] == '.':
                if i + 1 < n and _is_digit(s[i + 1]):
                    i += 1
                    while i < n and _is_digit(s[i]):
                        i += 1
                else:
                    raise ValueError("malformed number")

            text = s[start:i]
            tokens.append(('NUM', float(text), start))
            continue

        if _is_ident_start(c):
            start = i
            while i < n and _is_ident_char(s[i]):
                i += 1
            tokens.append(('IDENT', s[start:i], start))
            continue

        if c in '+-*/%^':
            tokens.append(('OP', c, i))
            i += 1
            continue

        if c == '(':
            tokens.append(('LPAREN', c, i))
            i += 1
            continue

        if c == ')':
            tokens.append(('RPAREN', c, i))
            i += 1
            continue

        raise ValueError(f"unexpected character {c!r}")

    return tokens


class _Parser:
    def __init__(self, tokens, variables):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables if variables is not None else {}

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("unexpected end of input")
        self.pos += 1
        return tok

    def parse_expression(self):
        left = self.parse_term()

        while True:
            tok = self.peek()
            if tok is not None and tok[0] == 'OP' and tok[1] in ('+', '-'):
                op = self.advance()[1]
                right = self.parse_term()
                if op == '+':
                    left = left + right
                else:
                    left = left - right
            else:
                break

        return left

    def parse_term(self):
        left = self.parse_unary()

        while True:
            tok = self.peek()
            if tok is not None and tok[0] == 'OP' and tok[1] in ('*', '/', '%'):
                op = self.advance()[1]
                right = self.parse_unary()

                if op == '*':
                    left = left * right
                elif op == '/':
                    if right == 0:
                        raise ValueError("division by zero")
                    left = left / right
                else:  # '%'
                    if right == 0:
                        raise ValueError("modulo by zero")
                    left = left % right
            else:
                break

        return left

    def parse_unary(self):
        tok = self.peek()
        if tok is not None and tok[0] == 'OP' and tok[1] == '-':
            self.advance()
            operand = self.parse_unary()
            return -operand
        else:
            return self.parse_power()

    def parse_power(self):
        left = self.parse_primary()

        tok = self.peek()
        if tok is not None and tok[0] == 'OP' and tok[1] == '^':
            self.advance()
            right = self.parse_unary()

            try:
                result = left ** right
            except ZeroDivisionError:
                raise ValueError("zero cannot be raised to a negative power")

            if isinstance(result, complex):
                raise ValueError("complex result not supported")

            return result

        return left

    def parse_primary(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("unexpected end of input")

        if tok[0] == 'NUM':
            self.advance()
            return float(tok[1])

        if tok[0] == 'IDENT':
            self.advance()
            name = tok[1]
            if name not in self.variables:
                raise ValueError(f"unknown variable {name}")
            return float(self.variables[name])

        if tok[0] == 'LPAREN':
            self.advance()
            val = self.parse_expression()

            tok = self.peek()
            if tok is None or tok[0] != 'RPAREN':
                raise ValueError("missing closing parenthesis")
            self.advance()

            return val

        raise ValueError("unexpected token")


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    tokens = _tokenize(expr)
    parser = _Parser(tokens, variables)

    result = parser.parse_expression()

    if parser.peek() is not None:
        raise ValueError("unexpected token")

    return float(result)
