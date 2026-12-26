"""Arithmetic expression evaluator with a hand-written tokenizer and
recursive-descent parser (no eval/exec/ast).

Grammar (loosest to tightest binding):
    expr   := term (('+' | '-') term)*
    term   := unary (('*' | '/' | '%') unary)*
    unary  := '-' unary | power            # unary minus binds looser than '^'
    power  := atom ('^' unary)?           # right-associative
    atom   := NUMBER | NAME | '(' expr ')'
"""

from __future__ import annotations


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")

    symbols: dict[str, float] = {} if variables is None else variables

    # --------------------------- Tokenizer ---------------------------
    tokens: list[tuple[str, str]] = []  # (kind, text); kind in {"num", "name"} or operator char
    i, n = 0, len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit():
            j = i + 1
            while j < n and expr[j].isdigit():
                j += 1
            if j < n and expr[j] == ".":
                j += 1
                if not (j < n and expr[j].isdigit()):
                    raise ValueError(f"malformed number starting at index {i}")
                while j < n and expr[j].isdigit():
                    j += 1
            tokens.append(("num", expr[i:j]))
            i = j
        elif ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (expr[j].isalnum() or expr[j] == "_"):
                j += 1
            tokens.append(("name", expr[i:j]))
            i = j
        elif ch in "+-*/%^()":
            tokens.append((ch, ch))
            i += 1
        else:
            raise ValueError(f"unexpected character {ch!r} at index {i}")

    if not tokens:
        raise ValueError("empty expression")

    # --------------------------- Parser ---------------------------
    pos = 0

    def peek() -> str | None:
        return tokens[pos][0] if pos < len(tokens) else None

    def advance() -> tuple[str, str]:
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok

    def parse_expr() -> float:
        value = parse_term()
        while peek() in ("+", "-"):
            op = advance()[0]
            rhs = parse_term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def parse_term() -> float:
        value = parse_unary()
        while peek() in ("*", "/", "%"):
            op = advance()[0]
            rhs = parse_unary()
            if op == "*":
                value = value * rhs
            else:
                if rhs == 0.0:
                    raise ValueError("division by zero" if op == "/" else "modulo by zero")
                value = value / rhs if op == "/" else value % rhs
        return value

    def parse_unary() -> float:
        if peek() == "-":
            advance()
            return -parse_unary()
        return parse_power()

    def parse_power() -> float:
        base = parse_atom()
        if peek() == "^":
            advance()
            exponent = parse_unary()  # right-associative; allows leading unary minus
            try:
                result = base ** exponent
            except ZeroDivisionError:
                raise ValueError("zero cannot be raised to a negative power")
            if isinstance(result, complex):
                raise ValueError("negative base raised to a fractional exponent")
            return float(result)
        return base

    def parse_atom() -> float:
        kind = peek()
        if kind == "num":
            return float(advance()[1])
        if kind == "name":
            name = advance()[1]
            if name not in symbols:
                raise ValueError(f"unknown variable: {name!r}")
            return float(symbols[name])
        if kind == "(":
            advance()
            value = parse_expr()
            if peek() != ")":
                raise ValueError("unbalanced parentheses")
            advance()
            return value
        if kind is None:
            raise ValueError("unexpected end of expression")
        raise ValueError(f"unexpected token {advance()[1]!r}")

    result = parse_expr()
    if pos != len(tokens):
        raise ValueError(f"unexpected token {tokens[pos][1]!r}")
    return float(result)
