"""Arithmetic expression evaluator implemented with a hand-written
iterative operator-precedence (shunting-yard) parser.

No use of eval/exec/ast or any parsing library.
"""

_DIGITS = "0123456789"
_IDENT_START = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"
_IDENT_CONT = _IDENT_START + _DIGITS

# precedence table; "neg" is unary minus (binds tighter than * / % but looser than ^)
_PREC = {
    "+": 1,
    "-": 1,
    "*": 2,
    "/": 2,
    "%": 2,
    "neg": 3,
    "^": 4,
}
_RIGHT_ASSOC = {"^", "neg"}


def evaluate(expr, variables=None):
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")
    if variables is None:
        variables = {}

    values = []  # operand stack (floats)
    ops = []     # operator stack: "+", "-", "*", "/", "%", "^", "neg", "("

    def apply(op):
        if op == "neg":
            if not values:
                raise ValueError("malformed expression")
            values[-1] = -values[-1]
            return
        if len(values) < 2:
            raise ValueError("malformed expression")
        b = values.pop()
        a = values.pop()
        try:
            if op == "+":
                r = a + b
            elif op == "-":
                r = a - b
            elif op == "*":
                r = a * b
            elif op == "/":
                if b == 0:
                    raise ValueError("division by zero")
                r = a / b
            elif op == "%":
                if b == 0:
                    raise ValueError("modulo by zero")
                r = a % b
            elif op == "^":
                r = a ** b
                if isinstance(r, complex):
                    raise ValueError("invalid exponentiation (complex result)")
            else:
                raise ValueError("unknown operator")
        except ZeroDivisionError:
            raise ValueError("division by zero")
        except OverflowError:
            raise ValueError("numeric overflow")
        values.append(float(r))

    i = 0
    n = len(expr)
    expect_operand = True

    while i < n:
        c = expr[i]

        if c.isspace():
            i += 1
            continue

        if c in _DIGITS:
            if not expect_operand:
                raise ValueError("unexpected number at position %d" % i)
            j = i
            while j < n and expr[j] in _DIGITS:
                j += 1
            if j < n and expr[j] == ".":
                k = j + 1
                if k < n and expr[k] in _DIGITS:
                    while k < n and expr[k] in _DIGITS:
                        k += 1
                    j = k
                else:
                    raise ValueError("malformed number at position %d" % i)
            try:
                values.append(float(expr[i:j]))
            except (ValueError, OverflowError):
                raise ValueError("malformed number at position %d" % i)
            i = j
            expect_operand = False
            continue

        if c in _IDENT_START:
            if not expect_operand:
                raise ValueError("unexpected identifier at position %d" % i)
            j = i
            while j < n and expr[j] in _IDENT_CONT:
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

        if c == "(":
            if not expect_operand:
                raise ValueError("unexpected '(' at position %d" % i)
            ops.append("(")
            i += 1
            continue

        if c == ")":
            if expect_operand:
                raise ValueError("unexpected ')' at position %d" % i)
            found = False
            while ops:
                op = ops.pop()
                if op == "(":
                    found = True
                    break
                apply(op)
            if not found:
                raise ValueError("unbalanced parentheses")
            i += 1
            expect_operand = False
            continue

        if c in "+-*/%^":
            if expect_operand:
                if c == "-":
                    # prefix operator: never pops anything
                    ops.append("neg")
                    i += 1
                    continue
                raise ValueError("unexpected operator %r at position %d" % (c, i))
            p = _PREC[c]
            right = c in _RIGHT_ASSOC
            while ops:
                top = ops[-1]
                if top == "(":
                    break
                tp = _PREC[top]
                if tp > p or (tp == p and not right):
                    apply(ops.pop())
                else:
                    break
            ops.append(c)
            i += 1
            expect_operand = True
            continue

        raise ValueError("unexpected character %r at position %d" % (c, i))

    if expect_operand:
        raise ValueError("malformed expression: unexpected end of input")

    while ops:
        op = ops.pop()
        if op == "(":
            raise ValueError("unbalanced parentheses")
        apply(op)

    if len(values) != 1:
        raise ValueError("malformed expression")

    return float(values[0])
