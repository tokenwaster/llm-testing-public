def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c in '+-*/%()^':
            tokens.append(c)
            i += 1
            continue
        if c.isdigit() or c == '.':
            start = i
            while i < n and (expr[i].isdigit() or expr[i] == '.'):
                i += 1
            tokens.append(expr[start:i])
            continue
        if c.isalpha() or c == '_':
            start = i
            while i < n and (expr[i].isalnum() or expr[i] == '_'):
                i += 1
            tokens.append(expr[start:i])
            continue
        raise ValueError("malformed syntax")
    pos = [0]
    def peek():
        if pos[0] < len(tokens):
            return tokens[pos[0]]
        return None
    def consume():
        pos[0] += 1
    def parse_primary():
        t = peek()
        if t == '(':
            consume()
            val = parse_expr()
            t2 = peek()
            if t2 != ')':
                raise ValueError("unbalanced parentheses")
            consume()
            return val
        else:
            if t is None:
                raise ValueError("malformed syntax")
            token = t
            consume()
            if token[0].isdigit() or token[0] == '.':
                return float(token)
            else:
                if token not in variables:
                    raise ValueError("unknown variable")
                return float(variables[token])
    def parse_unary():
        t = peek()
        if t == '-':
            consume()
            val = parse_power()
            return -val
        elif t == '+':
            consume()
            val = parse_power()
            return val
        else:
            return parse_primary()
    def parse_power():
        left = parse_unary()
        while True:
            t = peek()
            if t == '^':
                consume()
                right = parse_power()
                left = left ** right
            else:
                break
        return left
    def parse_term():
        left = parse_power()
        while True:
            t = peek()
            if t in ('*', '/', '%'):
                consume()
                right = parse_power()
                if t == '*':
                    left = left * right
                elif t == '/':
                    if right == 0:
                        raise ValueError("division by zero")
                    left = left / right
                else:
                    if right == 0:
                        raise ValueError("modulo by zero")
                    left = left % right
            else:
                break
        return left
    def parse_expr():
        left = parse_term()
        while True:
            t = peek()
            if t == '+':
                consume()
                right = parse_term()
                left = left + right
            elif t == '-':
                consume()
                right = parse_term()
                left = left - right
            else:
                break
        return left
    result = parse_expr()
    if pos[0] != len(tokens):
        raise ValueError("malformed syntax")
    return float(result)
