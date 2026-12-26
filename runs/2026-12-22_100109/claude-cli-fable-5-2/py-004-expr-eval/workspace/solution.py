def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")
    if variables is None:
        variables = {}

    # precedence; 'neg' is unary minus (looser than '^', tighter than '*')
    prec = {'+': 1, '-': 1, '*': 2, '/': 2, '%': 2, 'neg': 3, '^': 4}
    right_assoc = {'^'}

    values: list[float] = []
    ops: list[str] = []

    def apply(op: str) -> None:
        try:
            if op == 'neg':
                if not values:
                    raise ValueError("malformed expression")
                values.append(-values.pop())
                return
            if len(values) < 2:
                raise ValueError("malformed expression")
            b = values.pop()
            a = values.pop()
            if op == '+':
                r = a + b
            elif op == '-':
                r = a - b
            elif op == '*':
                r = a * b
            elif op == '/':
                if b == 0:
                    raise ValueError("division by zero")
                r = a / b
            elif op == '%':
                if b == 0:
                    raise ValueError("modulo by zero")
                r = a % b
            elif op == '^':
                r = a ** b
                if isinstance(r, complex):
                    raise ValueError("invalid exponentiation")
            else:
                raise ValueError("unknown operator")
            values.append(float(r))
        except ZeroDivisionError:
            raise ValueError("division by zero")
        except OverflowError:
            raise ValueError("numeric overflow")

    digits = "0123456789"
    n = len(expr)
    i = 0
    expect_operand = True

    while i < n:
        c = expr[i]
        if c in " \t\r\n\f\v":
            i += 1
            continue

        if c in digits or c == '.':
            if not expect_operand:
                raise ValueError("unexpected number at position %d" % i)
            j = i
            while j < n and expr[j] in digits:
                j += 1
            if j < n and expr[j] == '.':
                j += 1
                while j < n and expr[j] in digits:
                    j += 1
            text = expr[i:j]
            if text == '.':
                raise ValueError("malformed number at position %d" % i)
            try:
                values.append(float(text))
            except (ValueError, OverflowError):
                raise ValueError("malformed number at position %d" % i)
            i = j
            expect_operand = False
            continue

        if ('a' <= c <= 'z') or ('A' <= c <= 'Z') or c == '_':
            if not expect_operand:
                raise ValueError("unexpected identifier at position %d" % i)
            j = i
            while j < n and (('a' <= expr[j] <= 'z') or ('A' <= expr[j] <= 'Z')
                             or expr[j] == '_' or expr[j] in digits):
                j += 1
            name = expr[i:j]
            if name not in variables:
                raise ValueError("unknown variable: %s" % name)
            try:
                values.append(float(variables[name]))
            except (TypeError, ValueError, OverflowError):
                raise ValueError("invalid value for variable: %s" % name)
            i = j
            expect_operand = False
            continue

        if c == '(':
            if not expect_operand:
                raise ValueError("unexpected '(' at position %d" % i)
            ops.append('(')
            i += 1
            continue

        if c == ')':
            if expect_operand:
                raise ValueError("unexpected ')' at position %d" % i)
            while ops and ops[-1] != '(':
                apply(ops.pop())
            if not ops:
                raise ValueError("unbalanced parentheses")
            ops.pop()
            i += 1
            continue

        if c in "+-*/%^":
            if expect_operand:
                if c == '-':
                    ops.append('neg')
                    i += 1
                    continue
                raise ValueError("unexpected operator at position %d" % i)
            p = prec[c]
            while ops and ops[-1] != '(':
                tp = prec[ops[-1]]
                if tp > p or (tp == p and c not in right_assoc):
                    apply(ops.pop())
                else:
                    break
            ops.append(c)
            expect_operand = True
            i += 1
            continue

        raise ValueError("unexpected character %r at position %d" % (c, i))

    if expect_operand:
        raise ValueError("unexpected end of expression")

    while ops:
        op = ops.pop()
        if op == '(':
            raise ValueError("unbalanced parentheses")
        apply(op)

    if len(values) != 1:
        raise ValueError("malformed expression")
    return float(values[0])
