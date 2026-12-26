def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("Empty expression")
    pos, result = _parse_expr(tokens, 0, variables)
    if pos < len(tokens):
        raise ValueError("Unexpected token: " + tokens[pos])
    return float(result)


def _tokenize(expr):
    tokens = []
    i = 0
    while i < len(expr):
        if expr[i].isspace():
            i += 1
        elif expr[i] in '+-*/%^()':
            tokens.append(expr[i])
            i += 1
        elif expr[i].isdigit() or (expr[i] == '.' and i + 1 < len(expr) and expr[i + 1].isdigit()):
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            if j < len(expr) and expr[j] == '.':
                j += 1
                while j < len(expr) and expr[j].isdigit():
                    j += 1
            tokens.append(expr[i:j])
            i = j
        elif expr[i].isalpha() or expr[i] == '_':
            j = i
            while j < len(expr) and (expr[j].isalnum() or expr[j] == '_'):
                j += 1
            tokens.append(expr[i:j])
            i = j
        else:
            raise ValueError(f"Unexpected character: {expr[i]}")
    return tokens


def _parse_expr(tokens, pos, variables):
    return _parse_add(tokens, pos, variables)


def _parse_add(tokens, pos, variables):
    pos, left = _parse_mul(tokens, pos, variables)
    while pos < len(tokens) and tokens[pos] in ('+', '-'):
        op = tokens[pos]
        pos, right = _parse_mul(tokens, pos + 1, variables)
        if op == '+':
            left = left + right
        else:
            left = left - right
    return pos, left


def _parse_mul(tokens, pos, variables):
    pos, left = _parse_unary(tokens, pos, variables)
    while pos < len(tokens) and tokens[pos] in ('*', '/', '%'):
        op = tokens[pos]
        pos, right = _parse_unary(tokens, pos + 1, variables)
        if op == '*':
            left = left * right
        elif op == '/':
            if right == 0:
                raise ValueError("Division by zero")
            left = left / right
        else:
            if right == 0:
                raise ValueError("Modulo by zero")
            left = left % right
    return pos, left


def _parse_unary(tokens, pos, variables):
    if pos < len(tokens) and tokens[pos] == '-':
        pos, val = _parse_unary(tokens, pos + 1, variables)
        return pos, -val
    if pos < len(tokens) and tokens[pos] == '+':
        return _parse_unary(tokens, pos + 1, variables)
    return _parse_exp(tokens, pos, variables)


def _parse_exp(tokens, pos, variables):
    pos, base = _parse_atom(tokens, pos, variables)
    if pos < len(tokens) and tokens[pos] == '^':
        pos, exponent = _parse_unary(tokens, pos + 1, variables)
        return pos, base ** exponent
    return pos, base


def _parse_atom(tokens, pos, variables):
    if pos >= len(tokens):
        raise ValueError("Unexpected end of expression")
    tok = tokens[pos]
    if tok == '(':
        pos, val = _parse_expr(tokens, pos + 1, variables)
        if pos >= len(tokens) or tokens[pos] != ')':
            raise ValueError("Unbalanced parentheses")
        return pos + 1, val
    if tok == ')':
        raise ValueError("Unbalanced parentheses")
    if tok[0].isdigit() or tok[0] == '.':
        return pos + 1, float(tok)
    if tok[0].isalpha() or tok[0] == '_':
        if tok not in variables:
            raise ValueError(f"Unknown variable: {tok}")
        return pos + 1, float(variables[tok])
    raise ValueError(f"Unexpected token: {tok}")
