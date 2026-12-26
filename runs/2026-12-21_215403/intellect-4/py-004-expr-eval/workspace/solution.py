def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    var_map: dict[str, float] = {}
    if variables is not None:
        var_map = dict(variables)

    tokens = _tokenize(expr)
    parser = _Parser(tokens, var_map)
    value = parser.run()
    return float(value)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

_OPERATOR_CHARS = set("+-*/%^()")


def _tokenize(expr: str):
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c in " \t\r\n\f\v":
            i += 1
            continue
        if "0" <= c <= "9":
            j = i
            while j < n and "0" <= expr[j] <= "9":
                j += 1
            if j < n and expr[j] == ".":
                j += 1
                while j < n and "0" <= expr[j] <= "9":
                    j += 1
            tokens.append(("num", float(expr[i:j])))
            i = j
            continue
        if ("a" <= c <= "z") or ("A" <= c <= "Z") or c == "_":
            j = i
            while j < n and (
                ("a" <= expr[j] <= "z")
                or ("A" <= expr[j] <= "Z")
                or ("0" <= expr[j] <= "9")
                or expr[j] == "_"
            ):
                j += 1
            tokens.append(("ident", expr[i:j]))
            i = j
            continue
        if c in _OPERATOR_CHARS:
            tokens.append((c, c))
            i += 1
            continue
        raise ValueError("malformed syntax: unexpected character %r" % c)
    tokens.append(("eof", None))
    return tokens


# ---------------------------------------------------------------------------
# Parser (precedence climbing, right-associative ^)
# ---------------------------------------------------------------------------

# precedence: loosest -> tightest
_PREC = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "^": 4}
_UNARY_PREC = 3  # looser than '^' (4), tighter than '*'/'/'/'%' (2)


class _Parser:
    def __init__(self, tokens, var_map):
        self.toks = tokens
        self.i = 0
        self.vars = var_map

    # -- token helpers ------------------------------------------------------
    def _peek(self):
        return self.toks[self.i]

    def _next(self):
        tok = self.toks[self.i]
        if self.i < len(self.toks) - 1:
            self.i += 1
        else:
            self.i = len(self.toks)  # stick at eof
        return tok

    # -- entry --------------------------------------------------------------
    def run(self):
        value = self._parse(1)
        if self._peek()[0] != "eof":
            raise ValueError("malformed syntax: unexpected trailing tokens")
        return value

    # -- precedence climbing ------------------------------------------------
    def _parse(self, min_prec):
        left = self._unary()
        while True:
            tok = self._peek()
            kind = tok[0]
            if kind not in _PREC:
                break
            prec = _PREC[kind]
            if prec < min_prec:
                break
            self._next()  # consume operator
            if kind == "^":
                right = self._parse(prec)  # right-associative
            else:
                right = self._parse(prec + 1)  # left-associative
            left = self._apply(kind, left, right)
        return left

    # -- unary minus ---------------------------------------------------------
    def _unary(self):
        tok = self._peek()
        if tok[0] == "-":
            self._next()
            operand = self._parse(_UNARY_PREC)
            return -operand
        return self._atom()

    # -- atoms ---------------------------------------------------------------
    def _atom(self):
        tok = self._next()
        kind, val = tok
        if kind == "eof":
            raise ValueError("malformed syntax: unexpected end of expression")
        if kind == "num":
            return val
        if kind == "ident":
            if val not in self.vars:
                raise ValueError("unknown variable: %s" % val)
            raw = self.vars[val]
            try:
                return float(raw)
            except Exception:
                raise ValueError("invalid value for variable: %s" % val)
        if kind == "(":
            inner = self._parse(1)
            close = self._next()
            if close[0] != ")":
                raise ValueError("unbalanced parentheses: missing ')'")
            return inner
        raise ValueError("malformed syntax: unexpected token %r" % (val,))

    # -- operations ----------------------------------------------------------
    def _apply(self, op, a, b):
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                raise ValueError("division by zero")
            return a / b
        if op == "%":
            if b == 0:
                raise ValueError("modulo by zero")
            return a % b
        if op == "^":
            try:
                r = a ** b
            except ZeroDivisionError:
                raise ValueError("zero raised to a negative power")
            except OverflowError:
                raise ValueError("numeric result out of range")
            if isinstance(r, complex):
                raise ValueError("exponentiation result is not real")
            return r
        raise ValueError("malformed syntax: unknown operator %r" % op)
