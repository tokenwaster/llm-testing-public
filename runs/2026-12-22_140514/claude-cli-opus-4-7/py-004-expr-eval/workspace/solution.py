import re


_TOKEN_RE = re.compile(r'\s*(?:(\d+(?:\.\d+)?)|([a-zA-Z_][a-zA-Z0-9_]*)|([+\-*/%^()]))')


def _tokenize(expr: str):
    tokens = []
    pos = 0
    while pos < len(expr):
        if expr[pos].isspace():
            pos += 1
            continue
        m = _TOKEN_RE.match(expr, pos)
        if not m or m.start(0) > pos and expr[pos:m.start(0)].strip():
            raise ValueError(f"Unexpected character at {pos}: {expr[pos]!r}")
        if not m:
            raise ValueError(f"Unexpected character at {pos}: {expr[pos]!r}")
        num, name, op = m.group(1), m.group(2), m.group(3)
        if num is not None:
            tokens.append(('num', float(num)))
        elif name is not None:
            tokens.append(('name', name))
        else:
            tokens.append(('op', op))
        pos = m.end(0)
    tokens.append(('end', None))
    return tokens


def evaluate(expr: str, variables: dict = None) -> float:
    if variables is None:
        variables = {}
    tokens = _tokenize(expr)
    i = [0]

    def peek():
        return tokens[i[0]]

    def advance():
        tok = tokens[i[0]]
        i[0] += 1
        return tok

    # precedence for left-assoc binary ops
    PREC = {'+': 1, '-': 1, '*': 2, '/': 2, '%': 2}

    def parse_expr():
        return parse_binary(1)

    def parse_binary(min_prec):
        left = parse_unary()
        while True:
            kind, val = peek()
            if kind != 'op' or val not in PREC or PREC[val] < min_prec:
                break
            op = val
            advance()
            right = parse_binary(PREC[op] + 1)
            if op == '+':
                left = left + right
            elif op == '-':
                left = left - right
            elif op == '*':
                left = left * right
            elif op == '/':
                if right == 0:
                    raise ValueError("Division by zero")
                left = left / right
            elif op == '%':
                if right == 0:
                    raise ValueError("Modulo by zero")
                left = left % right
        return left

    def parse_unary():
        kind, val = peek()
        if kind == 'op' and val == '-':
            advance()
            return -parse_unary()
        if kind == 'op' and val == '+':
            advance()
            return parse_unary()
        return parse_power()

    def parse_power():
        base = parse_atom()
        kind, val = peek()
        if kind == 'op' and val == '^':
            advance()
            exp = parse_unary()  # right-assoc; unary looser than ^ handled by grammar
            return base ** exp
        return base

    def parse_atom():
        kind, val = peek()
        if kind == 'num':
            advance()
            return float(val)
        if kind == 'name':
            advance()
            if val not in variables:
                raise ValueError(f"Unknown variable: {val}")
            return float(variables[val])
        if kind == 'op' and val == '(':
            advance()
            result = parse_expr()
            k, v = peek()
            if k != 'op' or v != ')':
                raise ValueError("Unbalanced parentheses")
            advance()
            return result
        raise ValueError(f"Unexpected token: {val!r}")

    try:
        result = parse_expr()
    except IndexError:
        raise ValueError("Malformed expression")
    kind, val = peek()
    if kind != 'end':
        raise ValueError(f"Unexpected trailing token: {val!r}")
    return float(result)
