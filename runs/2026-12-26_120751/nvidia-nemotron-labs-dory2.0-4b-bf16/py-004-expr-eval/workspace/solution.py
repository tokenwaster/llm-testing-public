def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}

    # ---------- tokenizer ----------
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch in ' \t\n\r':
            i += 1
            continue
        if ch == '(':
            tokens.append(('LP', '('))
            i += 1
            continue
        if ch == ')':
            tokens.append(('RP', ')'))
            i += 1
            continue
        if ch in '+-*/%^':
            tokens.append(('OP', ch))
            i += 1
            continue
        if ch.isalpha() or ch == '_':
            j = i
            while j < n and (expr[j].isalnum() or expr[j] == '_'):
                j += 1
            var = expr[i:j]
            tokens.append(('VAR', var))
            i = j
            continue
        if ch.isdigit() or ch == '.':
            j = i
            while j < n and (expr[j].isdigit() or expr[j] == '.'):
                j += 1
            num_str = expr[i:j]
            try:
                num = float(num_str)
            except ValueError:
                raise ValueError(f"invalid number: {num_str}")
            tokens.append(('NUM', num))
            i = j
            continue
        raise ValueError(f"unexpected character: {ch!r}")

    # ---------- parser ----------
    class Parser:
        def __init__(self, tokens, variables):
            self.tokens = tokens
            self.i = 0
            self.variables = variables

        def peek(self):
            if self.i < len(self.tokens):
                return self.tokens[self.i]
            return None

        def consume(self):
            tok = self.tokens[self.i]
            self.i += 1
            return tok

        def parse(self):
            result = self.parse_expr()
            if self.peek() is not None:
                raise ValueError("unexpected token")
            return result

        def parse_expr(self):
            result = self.parse_term()
            while self.peek() is not None and self.peek()[0] == 'OP' and self.peek()[1] in ('+', '-'):
                op = self.consume()
                rhs = self.parse_term()
                if op[1] == '+':
                    result = result + rhs
                else:
                    result = result - rhs
            return result

        def parse_term(self):
            result = self.parse_factor()
            while self.peek() is not None and self.peek()[0] == 'OP' and self.peek()[1] in ('*', '/', '%'):
                op = self.consume()
                rhs = self.parse_factor()
                if op[1] == '*':
                    result = result * rhs
                elif op[1] == '/':
                    if rhs == 0.0:
                        raise ValueError("division by zero")
                    result = result / rhs
                elif op[1] == '%':
                    if rhs == 0.0:
                        raise ValueError("modulo by zero")
                    result = result % rhs
            return result

        def parse_factor(self):
            result = self.parse_unary()
            while self.peek() is not None and self.peek()[0] == 'OP' and self.peek()[1] == '^':
                op = self.consume()
                rhs = self.parse_factor()
                result = result ** rhs
            return result

        def parse_unary(self):
            tok = self.peek()
            if tok is not None and tok[0] == 'OP' and tok[1] == '-':
                self.consume()
                operand = self.parse_factor()
                return -operand
            return self.parse_primary()

        def parse_primary(self):
            tok = self.peek()
            if tok is None:
                raise ValueError("unexpected end of expression")
            if tok[0] == 'NUM':
                self.consume()
                return tok[1]
            if tok[0] == 'VAR':
                var_name = tok[1]
                self.consume()
                if var_name not in self.variables:
                    raise ValueError(f"unknown variable: {var_name}")
                return self.variables[var_name]
            if tok[0] == 'LP':
                self.consume()
                result = self.parse_expr()
                if self.peek() is None or self.peek()[0] != 'RP':
                    raise ValueError("unbalanced parentheses")
                self.consume()
                return result
            if tok[0] == 'RP':
                raise ValueError("unexpected )")
            raise ValueError(f"unexpected token: {tok}")

    parser = Parser(tokens, variables)
    return parser.parse()
