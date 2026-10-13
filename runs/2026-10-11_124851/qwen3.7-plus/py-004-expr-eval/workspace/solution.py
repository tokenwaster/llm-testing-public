def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}

    # Tokenizer
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
        elif c.isdigit() or c == '.':
            j = i
            has_dot = False
            while j < n and (expr[j].isdigit() or expr[j] == '.'):
                if expr[j] == '.':
                    if has_dot:
                        break
                    has_dot = True
                j += 1
            tokens.append(('NUMBER', float(expr[i:j])))
            i = j
        elif c.isalpha() or c == '_':
            j = i
            while j < n and (expr[j].isalnum() or expr[j] == '_'):
                j += 1
            tokens.append(('VARIABLE', expr[i:j]))
            i = j
        elif c == '+':
            tokens.append(('PLUS', '+'))
            i += 1
        elif c == '-':
            tokens.append(('MINUS', '-'))
            i += 1
        elif c == '*':
            tokens.append(('STAR', '*'))
            i += 1
        elif c == '/':
            tokens.append(('SLASH', '/'))
            i += 1
        elif c == '%':
            tokens.append(('PERCENT', '%'))
            i += 1
        elif c == '^':
            tokens.append(('CARET', '^'))
            i += 1
        elif c == '(':
            tokens.append(('LPAREN', '('))
            i += 1
        elif c == ')':
            tokens.append(('RPAREN', ')'))
            i += 1
        else:
            raise ValueError(f"Unexpected character: {c!r}")

    tokens.append(('EOF', None))

    pos = 0

    def peek():
        return tokens[pos]

    def consume():
        nonlocal pos
        t = tokens[pos]
        pos += 1
        return t

    def expect(kind):
        t = consume()
        if t[0] != kind:
            raise ValueError(f"Expected {kind}, got {t[0]}")
        return t

    def parse_expr():
        result = parse_term()
        while peek()[0] in ('PLUS', 'MINUS'):
            op = consume()
            right = parse_term()
            if op[0] == 'PLUS':
                result = result + right
            else:
                result = result - right
        return result

    def parse_term():
        result = parse_unary()
        while peek()[0] in ('STAR', 'SLASH', 'PERCENT'):
            op = consume()
            right = parse_unary()
            if op[0] == 'STAR':
                result = result * right
            elif op[0] == 'SLASH':
                if right == 0:
                    raise ValueError("Division by zero")
                result = result / right
            else:
                if right == 0:
                    raise ValueError("Modulo by zero")
                result = result % right
        return result

    def parse_unary():
        if peek()[0] in ('PLUS', 'MINUS'):
            op = consume()
            operand = parse_unary()
            if op[0] == 'MINUS':
                return -operand
            return operand
        return parse_power()

    def parse_power():
        base = parse_atom()
        if peek()[0] == 'CARET':
            consume()
            exponent = parse_unary()
            return base ** exponent
        return base

    def parse_atom():
        t = peek()
        if t[0] == 'NUMBER':
            consume()
            return t[1]
        elif t[0] == 'VARIABLE':
            consume()
            name = t[1]
            if name not in variables:
                raise ValueError(f"Unknown variable: {name}")
            return float(variables[name])
        elif t[0] == 'LPAREN':
            consume()
            result = parse_expr()
            if peek()[0] != 'RPAREN':
                raise ValueError("Unbalanced parentheses: missing ')'")
            consume()
            return result
        elif t[0] == 'EOF':
            raise ValueError("Unexpected end of expression")
        else:
            raise ValueError(f"Unexpected token: {t}")

    result = parse_expr()
    if peek()[0] != 'EOF':
        raise ValueError(f"Unexpected token after expression: {peek()}")
    return float(result)
