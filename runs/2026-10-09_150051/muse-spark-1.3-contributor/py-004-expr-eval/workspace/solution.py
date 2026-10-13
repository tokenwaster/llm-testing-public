def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")
    if variables is None:
        variables = {}
    n = len(expr)
    pos = 0

    def skip():
        nonlocal pos
        while pos < n and expr[pos].isspace():
            pos += 1

    def parse_expression():
        nonlocal pos
        v = parse_term()
        while True:
            skip()
            if pos < n and (expr[pos] == "+" or expr[pos] == "-"):
                op = expr[pos]
                pos += 1
                rhs = parse_term()
                if op == "+":
                    v = v + rhs
                else:
                    v = v - rhs
            else:
                break
        return v

    def parse_term():
        nonlocal pos
        v = parse_unary()
        while True:
            skip()
            if pos < n and (expr[pos] == "*" or expr[pos] == "/" or expr[pos] == "%"):
                op = expr[pos]
                pos += 1
                rhs = parse_unary()
                if op == "*":
                    v = v * rhs
                elif op == "/":
                    if rhs == 0:
                        raise ValueError("division by zero")
                    v = v / rhs
                else:
                    if rhs == 0:
                        raise ValueError("modulo by zero")
                    v = v % rhs
            else:
                break
        return v

    def parse_unary():
        nonlocal pos
        skip()
        if pos < n and expr[pos] == "-":
            pos += 1
            return -parse_unary()
        return parse_power()

    def parse_power():
        nonlocal pos
        base = parse_primary()
        skip()
        if pos < n and expr[pos] == "^":
            pos += 1
            exp = parse_unary()
            try:
                r = base ** exp
            except ZeroDivisionError:
                raise ValueError("division by zero in power")
            except ValueError as e:
                raise ValueError(str(e))
            except OverflowError as e:
                raise ValueError(str(e))
            if isinstance(r, complex):
                raise ValueError("complex result")
            return float(r)
        return base

    def is_letter(c):
        return ("a" <= c <= "z") or ("A" <= c <= "Z") or c == "_"

    def is_letter_or_digit(c):
        return ("a" <= c <= "z") or ("A" <= c <= "Z") or ("0" <= c <= "9") or c == "_"

    def is_digit(c):
        return "0" <= c <= "9"

    def parse_primary():
        nonlocal pos
        skip()
        if pos >= n:
            raise ValueError("unexpected end of expression")
        c = expr[pos]
        if c == "(":
            pos += 1
            v = parse_expression()
            skip()
            if pos >= n or expr[pos] != ")":
                raise ValueError("unbalanced parentheses")
            pos += 1
            return v
        elif is_digit(c):
            start = pos
            while pos < n and is_digit(expr[pos]):
                pos += 1
            if pos < n and expr[pos] == ".":
                if pos + 1 < n and is_digit(expr[pos + 1]):
                    pos += 1
                    while pos < n and is_digit(expr[pos]):
                        pos += 1
                # else leave '.' unconsumed so outer check fails
            num_s = expr[start:pos]
            try:
                return float(num_s)
            except Exception:
                raise ValueError("invalid number")
        elif is_letter(c):
            start = pos
            pos += 1
            while pos < n and is_letter_or_digit(expr[pos]):
                pos += 1
            name = expr[start:pos]
            if name not in variables:
                raise ValueError("unknown variable: " + name)
            try:
                return float(variables[name])
            except ValueError:
                raise
            except Exception:
                raise ValueError("invalid variable value")
        else:
            raise ValueError("unexpected character: " + c)

    skip()
    if pos >= n:
        raise ValueError("empty expression")
    result = parse_expression()
    skip()
    if pos != n:
        raise ValueError("trailing characters")
    return float(result)
