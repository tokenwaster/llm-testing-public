class _Token:
    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind: str, value: str | None, pos: int) -> None:
        self.kind = kind
        self.value = value
        self.pos = pos


_UNARY_MINUS = "u-"
_BINARY_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "^": 4}
_RIGHT_ASSOCIATIVE = {"^"}
_UNARY_PRECEDENCE = 3


def _is_digit(ch: str) -> bool:
    return "0" <= ch <= "9"


def _is_identifier_start(ch: str) -> bool:
    return ch == "_" or ("a" <= ch <= "z") or ("A" <= ch <= "Z")


def _is_identifier_char(ch: str) -> bool:
    return _is_identifier_start(ch) or _is_digit(ch)


def _tokenize(expr: str) -> list[_Token]:
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")

    tokens: list[_Token] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if _is_digit(ch):
            start = i
            while i < n and _is_digit(expr[i]):
                i += 1

            if i < n and expr[i] == ".":
                dot_pos = i
                i += 1
                if i >= n or not _is_digit(expr[i]):
                    raise ValueError(f"malformed number at position {dot_pos}")
                while i < n and _is_digit(expr[i]):
                    i += 1

            tokens.append(_Token("NUMBER", expr[start:i], start))
            continue

        if _is_identifier_start(ch):
            start = i
            while i < n and _is_identifier_char(expr[i]):
                i += 1
            tokens.append(_Token("NAME", expr[start:i], start))
            continue

        if ch in "+-*/%^":
            tokens.append(_Token("OP", ch, i))
            i += 1
            continue

        if ch == "(":
            tokens.append(_Token("LPAREN", ch, i))
            i += 1
            continue

        if ch == ")":
            tokens.append(_Token("RPAREN", ch, i))
            i += 1
            continue

        raise ValueError(f"unexpected character {ch!r} at position {i}")

    tokens.append(_Token("EOF", None, n))
    return tokens


def _stack_precedence(op: str) -> int:
    if op == _UNARY_MINUS:
        return _UNARY_PRECEDENCE
    return _BINARY_PRECEDENCE[op]


def _to_rpn(tokens: list[_Token]) -> list[_Token]:
    output: list[_Token] = []
    stack: list[_Token] = []
    expect_operand = True

    for tok in tokens:
        if tok.kind == "EOF":
            break

        if tok.kind in ("NUMBER", "NAME"):
            if not expect_operand:
                raise ValueError(f"malformed expression at position {tok.pos}")
            output.append(tok)
            expect_operand = False

        elif tok.kind == "OP":
            op = tok.value

            if expect_operand:
                if op == "-":
                    stack.append(_Token("OP", _UNARY_MINUS, tok.pos))
                else:
                    raise ValueError(f"malformed expression at position {tok.pos}")
            else:
                if op not in _BINARY_PRECEDENCE:
                    raise ValueError(f"unsupported operator {op!r} at position {tok.pos}")

                precedence = _BINARY_PRECEDENCE[op]
                while stack and stack[-1].kind == "OP":
                    top_op = stack[-1].value
                    top_precedence = _stack_precedence(top_op)

                    if top_precedence > precedence or (
                        top_precedence == precedence and op not in _RIGHT_ASSOCIATIVE
                    ):
                        output.append(stack.pop())
                    else:
                        break

                stack.append(_Token("OP", op, tok.pos))
                expect_operand = True

        elif tok.kind == "LPAREN":
            if not expect_operand:
                raise ValueError(f"malformed expression at position {tok.pos}")
            stack.append(tok)
            expect_operand = True

        elif tok.kind == "RPAREN":
            if expect_operand:
                raise ValueError(f"malformed expression at position {tok.pos}")

            while stack and stack[-1].kind == "OP":
                output.append(stack.pop())

            if not stack or stack[-1].kind != "LPAREN":
                raise ValueError("unbalanced parentheses")

            stack.pop()
            expect_operand = False

        else:
            raise ValueError("malformed expression")

    if expect_operand:
        if any(tok.kind == "LPAREN" for tok in stack):
            raise ValueError("unbalanced parentheses")
        raise ValueError("malformed expression")

    while stack:
        tok = stack.pop()
        if tok.kind == "LPAREN":
            raise ValueError("unbalanced parentheses")
        output.append(tok)

    return output


def _lookup(variables: dict[str, float], name: str, pos: int) -> float:
    if name not in variables:
        raise ValueError(f"unknown variable {name!r} at position {pos}")
    try:
        return float(variables[name])
    except (TypeError, ValueError):
        raise ValueError(f"variable {name!r} is not numeric") from None


def _binary(op: str, left: float, right: float) -> float:
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op == "*":
        return left * right
    if op == "/":
        if right == 0:
            raise ValueError("division by zero")
        return left / right
    if op == "%":
        if right == 0:
            raise ValueError("modulo by zero")
        return left % right
    raise ValueError(f"unsupported operator {op!r}")


def _power(base: float, exponent: float) -> float:
    try:
        result = base**exponent
    except ZeroDivisionError as exc:
        raise ValueError("division by zero") from exc
    except OverflowError as exc:
        raise ValueError("numeric overflow") from exc
    except ValueError as exc:
        raise ValueError(f"invalid exponentiation: {exc}") from exc

    if isinstance(result, complex):
        raise ValueError("exponentiation produced a complex result")

    return float(result)


def _evaluate_rpn(rpn: list[_Token], variables: dict[str, float]) -> float:
    values: list[float] = []

    for tok in rpn:
        if tok.kind == "NUMBER":
            values.append(float(tok.value))
        elif tok.kind == "NAME":
            values.append(_lookup(variables, tok.value, tok.pos))
        elif tok.kind == "OP":
            if tok.value == _UNARY_MINUS:
                if not values:
                    raise ValueError("malformed expression")
                values.append(-values.pop())
            else:
                if len(values) < 2:
                    raise ValueError("malformed expression")
                right = values.pop()
                left = values.pop()
                if tok.value == "^":
                    values.append(_power(left, right))
                else:
                    values.append(_binary(tok.value, left, right))
        else:
            raise ValueError("malformed expression")

    if len(values) != 1:
        raise ValueError("malformed expression")

    return float(values[0])


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    tokens = _tokenize(expr)
    rpn = _to_rpn(tokens)
    return _evaluate_rpn(rpn, {} if variables is None else variables)
