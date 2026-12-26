import math

_BINARY_INFO = {
    "+": (1, True),
    "-": (1, True),
    "*": (2, True),
    "/": (2, True),
    "%": (2, True),
    "^": (4, False),
}

_UNARY_PRECEDENCE = 3
_LPAREN = ("lparen", "(", 0, False, 0)
_UNARY_MINUS = ("op", "u-", _UNARY_PRECEDENCE, False, 1)


def _is_digit(ch):
    return "0" <= ch <= "9"


def _is_alpha(ch):
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z")


def _is_ident_start(ch):
    return _is_alpha(ch) or ch == "_"


def _is_ident_continue(ch):
    return _is_ident_start(ch) or _is_digit(ch)


def _tokenize(expr):
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")

    tokens = []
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
                if i + 1 >= n or not _is_digit(expr[i + 1]):
                    raise ValueError("Malformed number")
                i += 1
                while i < n and _is_digit(expr[i]):
                    i += 1

            text = expr[start:i]
            try:
                value = float(text)
            except Exception:
                raise ValueError("Malformed number") from None

            tokens.append(("NUM", value))
            continue

        if _is_ident_start(ch):
            start = i
            i += 1
            while i < n and _is_ident_continue(expr[i]):
                i += 1
            tokens.append(("VAR", expr[start:i]))
            continue

        if ch in "+-*/%^":
            tokens.append(("OP", ch))
            i += 1
            continue

        if ch == "(":
            tokens.append(("LP", ch))
            i += 1
            continue

        if ch == ")":
            tokens.append(("RP", ch))
            i += 1
            continue

        raise ValueError("Invalid character")

    tokens.append(("EOF", ""))
    return tokens


def _lookup_variable(name, variables):
    try:
        value = variables[name]
    except Exception:
        raise ValueError("Unknown variable: " + name) from None

    try:
        return float(value)
    except Exception:
        raise ValueError("Invalid value for variable: " + name) from None


def _power(left, right):
    left = float(left)
    right = float(right)

    if left == 0.0 and right < 0.0:
        raise ValueError("division by zero")

    try:
        return float(math.pow(left, right))
    except OverflowError:
        sign = 1.0
        if left < 0.0:
            try:
                if right.is_integer() and abs(math.fmod(right, 2.0)) == 1.0:
                    sign = -1.0
            except Exception:
                pass
        return sign * math.inf
    except ZeroDivisionError:
        raise ValueError("division by zero") from None
    except Exception:
        raise ValueError("invalid exponentiation") from None


def _apply_binary(symbol, left, right):
    left = float(left)
    right = float(right)

    try:
        if symbol == "+":
            return left + right
        if symbol == "-":
            return left - right
        if symbol == "*":
            return left * right
        if symbol == "/":
            if right == 0.0:
                raise ValueError("division by zero")
            return left / right
        if symbol == "%":
            if right == 0.0:
                raise ValueError("division by zero")
            return left % right
        if symbol == "^":
            return _power(left, right)
        raise ValueError("Malformed syntax")
    except ZeroDivisionError:
        raise ValueError("division by zero") from None


def _apply_op(op, operands):
    if op[0] != "op":
        raise ValueError("Unbalanced parentheses")

    _, symbol, _, _, arity = op

    if arity == 1:
        if not operands:
            raise ValueError("Malformed syntax")
        operands.append(-float(operands.pop()))
        return

    if len(operands) < 2:
        raise ValueError("Malformed syntax")

    right = operands.pop()
    left = operands.pop()
    operands.append(float(_apply_binary(symbol, left, right)))


def _should_pop(top, current_precedence, current_left_associative):
    if top[0] != "op":
        return False

    top_precedence = top[2]
    return top_precedence > current_precedence or (
        top_precedence == current_precedence and current_left_associative
    )


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if variables is None:
        variables = {}

    try:
        tokens = _tokenize(expr)
        operands = []
        operators = []
        expect_operand = True

        for kind, value in tokens:
            if kind == "EOF":
                break

            if kind == "NUM":
                if not expect_operand:
                    raise ValueError("Malformed syntax")
                operands.append(float(value))
                expect_operand = False

            elif kind == "VAR":
                if not expect_operand:
                    raise ValueError("Malformed syntax")
                operands.append(_lookup_variable(value, variables))
                expect_operand = False

            elif kind == "LP":
                if not expect_operand:
                    raise ValueError("Malformed syntax")
                operators.append(_LPAREN)
                expect_operand = True

            elif kind == "RP":
                if expect_operand:
                    raise ValueError("Malformed syntax")

                found_lparen = False
                while operators:
                    top = operators[-1]
                    if top[0] == "lparen":
                        operators.pop()
                        found_lparen = True
                        break
                    _apply_op(operators.pop(), operands)

                if not found_lparen:
                    raise ValueError("Unbalanced parentheses")

                expect_operand = False

            elif kind == "OP":
                symbol = value

                if symbol == "-" and expect_operand:
                    operators.append(_UNARY_MINUS)
                    expect_operand = True
                    continue

                if expect_operand or symbol not in _BINARY_INFO:
                    raise ValueError("Malformed syntax")

                precedence, left_associative = _BINARY_INFO[symbol]
                while operators and _should_pop(
                    operators[-1], precedence, left_associative
                ):
                    _apply_op(operators.pop(), operands)

                operators.append(("op", symbol, precedence, left_associative, 2))
                expect_operand = True

            else:
                raise ValueError("Malformed syntax")

        if expect_operand:
            raise ValueError("Malformed syntax")

        while operators:
            if operators[-1][0] == "lparen":
                raise ValueError("Unbalanced parentheses")
            _apply_op(operators.pop(), operands)

        if len(operands) != 1:
            raise ValueError("Malformed syntax")

        return float(operands[0])

    except ValueError:
        raise
    except ZeroDivisionError:
        raise ValueError("division by zero") from None
    except OverflowError:
        raise ValueError("numeric overflow") from None
