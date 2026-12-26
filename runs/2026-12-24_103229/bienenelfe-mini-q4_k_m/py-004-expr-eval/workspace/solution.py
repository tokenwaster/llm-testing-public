def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}
    
    # Tokenize
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c in '()+-*/%^':
            tokens.append(c)
            i += 1
        elif c.isdigit() or c == '.':
            start = i
            while i < n and (expr[i].isdigit() or expr[i] == '.'):
                i += 1
            tokens.append(expr[start:i])
        elif c.isalpha() or c == '_':
            start = i
            while i < n and (expr[i].isalnum() or expr[i] == '_'):
                i += 1
            tokens.append(expr[start:i])
        else:
            raise ValueError("malformed syntax")
    
    pos = 0
    def parse_expr():
        nonlocal pos
        val = parse_term()
        while pos < len(tokens) and tokens[pos] in ('+', '-'):
            op = tokens[pos]
            pos += 1
            right = parse_term()
            if op == '+':
                val = val + right
            else:
                val = val - right
        return val
    
    def parse_term():
        nonlocal pos
        val = parse_factor()
        while pos < len(tokens) and tokens[pos] in ('*', '/', '%'):
            op = tokens[pos]
            pos += 1
            right = parse_factor()
            if op == '*':
                val = val * right
            elif op == '/':
                if right == 0:
                    raise ValueError("division by zero")
                val = val / right
            else:
                if right == 0:
                    raise ValueError("modulo by zero")
                val = val % right
        return val
    
    def parse_factor():
        nonlocal pos
        token = tokens[pos] if pos < len(tokens) else None
        if token == '-':
            pos += 1
            val = parse_factor()
            return -val
        if token == '+':
            pos += 1
            val = parse_factor()
            return val
        if token == '(':
            pos += 1
            val = parse_expr()
            if pos >= len(tokens) or tokens[pos] != ')':
                raise ValueError("unbalanced parentheses")
            pos += 1
            return val
        
        token_str = tokens[pos]
        pos += 1
        if token_str[0].isdigit() or token_str[0] == '.':
            val = float(token_str)
        else:
            name = token_str
            if name not in variables:
                raise ValueError("unknown variable " + name)
            val = float(variables[name])
        
        while pos < len(tokens) and tokens[pos] == '^':
            pos += 1
            right = parse_factor()
            val = val ** right
        return val
    
    result = parse_expr()
    if pos != len(tokens):
        raise ValueError("malformed syntax")
    return float(result)
