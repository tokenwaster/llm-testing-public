def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}

    # ---------- tokenizer ----------
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c.isdigit() or (c == '.' and i + 1 < n and expr[i + 1].isdigit()):
            start = i
            has_dot = False
            while i < n and (expr[i].isdigit() or expr[i] == '.'):
                if expr[i] == '.':
                    if has_dot:
                        break
                    has_dot = True
                i += 1
            num_str = expr[start:i]
            try:
                tokens.append(('NUMBER', float(num_str)))
            except ValueError:
                raise ValueError('Invalid number')
            continue
        if c.isalpha() or c == '_':
            start = i
            i += 1
            while i < n and (expr[i].isalnum() or expr[i] == '_'):
                i += 1
            tokens.append(('IDENT', expr[start:i]))
            continue
        if c == '(' or c == ')':
            tokens.append(('LPAREN' if c == '(' else 'RPAREN', c))
            i += 1
            continue
        if c in '+-*/%^':
            tokens.append(('OP', c))
            i += 1
            continue
        raise ValueError(f'Invalid character {c!r}')

    # ---------- parser ----------
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def advance():
        nonlocal pos
        t = peek()
        pos += 1
        return t

    def parse_expression():
        return parse_additive()

    def parse_additive():
        left = parse_term()
        while True:
            t = peek()
            if t and t[0] == 'OP' and t[1] in ('+', '-'):
                op = t[1]
                advance()
                right = parse_term()
                left = left + right if op == '+' else left - right
            else:
                break
        return left

    def parse_term():
        left = parse_unary()
        while True:
            t = peek()
            if t and t[0] == 'OP' and t[1] in ('*', '/', '%'):
                op = t[1]
                advance()
                right = parse_unary()
                if op == '*':
                    left = left * right
                elif op == '/':
                    if right == 0:
                        raise ValueError('Division by zero')
                    left = left / right
                else:
                    if right == 0:
                        raise ValueError('Modulo by zero')
                    left = left % right
            else:
                break
        return left

    def parse_unary():
        t = peek()
        if t and t[0] == 'OP' and t[1] == '-':
            advance()
            operand = parse_unary()
            return -operand
        return parse_power()

    def parse_power():
        left = parse_primary()
        t = peek()
        if t and t[0] == 'OP' and t[1] == '^':
            advance()
            right = parse_unary()          # right side may start with unary
            try:
                left = left ** right
            except ZeroDivisionError:
                raise ValueError('Division by zero')
            except ValueError:
                raise ValueError('Invalid exponentiation')
        return left

    def parse_primary():
        t = peek()
        if t is None:
            raise ValueError('Unexpected end of expression')
        if t[0] == 'NUMBER':
            advance()
            return t[1]
        if t[0] == 'IDENT':
            advance()
            name = t[1]
            if name not in variables:
                raise ValueError(f'Unknown variable {name}')
            return float(variables[name])
        if t[0] == 'LPAREN':
            advance()
            val = parse_expression()
            if not peek() or peek()[0] != 'RPAREN':
                raise ValueError('Unbalanced parentheses')
            advance()
            return val
        raise ValueError('Unexpected token')

    result = parse_expression()
    if peek() is not None:
        raise ValueError('Malformed syntax')
    return float(result)
