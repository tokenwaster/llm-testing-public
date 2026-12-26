class _JSONError(Exception):
    pass


_MISSING = object()
_WS = " \t\n\r"
_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


class _Parser:
    __slots__ = ("s", "n", "i")

    def __init__(self, s):
        self.s = s
        self.n = len(s)
        self.i = 0

    @staticmethod
    def _is_digit(ch):
        return "0" <= ch <= "9"

    def skip_ws(self):
        s = self.s
        n = self.n
        i = self.i
        while i < n and s[i] in _WS:
            i += 1
        self.i = i

    def _read_hex4(self):
        if self.i + 4 > self.n:
            raise _JSONError

        s = self.s
        code = 0
        for j in range(4):
            c = s[self.i + j]
            o = ord(c)
            if 48 <= o <= 57:
                d = o - 48
            elif 65 <= o <= 70:
                d = o - 55
            elif 97 <= o <= 102:
                d = o - 87
            else:
                raise _JSONError
            code = (code << 4) | d

        self.i += 4
        return code

    def parse_string(self):
        s = self.s
        n = self.n

        if self.i >= n or s[self.i] != '"':
            raise _JSONError

        self.i += 1
        parts = []
        start = self.i

        while self.i < n:
            c = s[self.i]

            if c == '"':
                parts.append(s[start:self.i])
                self.i += 1
                return "".join(parts)

            if c == "\\":
                parts.append(s[start:self.i])
                self.i += 1
                if self.i >= n:
                    raise _JSONError

                e = s[self.i]
                self.i += 1

                if e in _ESCAPES:
                    parts.append(_ESCAPES[e])
                elif e == "u":
                    code = self._read_hex4()

                    if 0xD800 <= code <= 0xDBFF:
                        save = self.i
                        if save + 1 < n and s[save] == "\\" and s[save + 1] == "u":
                            self.i = save + 2
                            low = self._read_hex4()
                            if 0xDC00 <= low <= 0xDFFF:
                                code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                            else:
                                self.i = save

                    parts.append(chr(code))
                else:
                    raise _JSONError

                start = self.i
            elif ord(c) < 0x20:
                raise _JSONError
            else:
                self.i += 1

        raise _JSONError

    def parse_number(self):
        s = self.s
        n = self.n
        i = self.i
        start = i

        if i < n and s[i] == "-":
            i += 1

        if i >= n:
            raise _JSONError

        if s[i] == "0":
            i += 1
            if i < n and self._is_digit(s[i]):
                raise _JSONError
        elif "1" <= s[i] <= "9":
            i += 1
            while i < n and self._is_digit(s[i]):
                i += 1
        else:
            raise _JSONError

        is_float = False

        if i < n and s[i] == ".":
            is_float = True
            i += 1
            if i >= n or not self._is_digit(s[i]):
                raise _JSONError
            while i < n and self._is_digit(s[i]):
                i += 1

        if i < n and (s[i] == "e" or s[i] == "E"):
            is_float = True
            i += 1
            if i < n and (s[i] == "+" or s[i] == "-"):
                i += 1
            if i >= n or not self._is_digit(s[i]):
                raise _JSONError
            while i < n and self._is_digit(s[i]):
                i += 1

        self.i = i
        num = s[start:i]

        if is_float:
            try:
                return float(num)
            except (ValueError, OverflowError):
                raise _JSONError

        neg = False
        pos = 0
        if num and num[0] == "-":
            neg = True
            pos = 1

        value = 0
        while pos < len(num):
            value = value * 10 + (ord(num[pos]) - 48)
            pos += 1

        return -value if neg else value

    def parse_literal(self, word, value):
        if self.s.startswith(word, self.i):
            self.i += len(word)
            return value
        raise _JSONError

    def parse_simple_value(self):
        self.skip_ws()
        if self.i >= self.n:
            raise _JSONError

        c = self.s[self.i]

        if c == '"':
            return self.parse_string()
        if c == "t":
            return self.parse_literal("true", True)
        if c == "f":
            return self.parse_literal("false", False)
        if c == "n":
            return self.parse_literal("null", None)
        if c == "-" or self._is_digit(c):
            return self.parse_number()

        raise _JSONError

    def parse_document(self):
        stack = []
        result = _MISSING

        def close_top():
            nonlocal result

            if not stack:
                raise _JSONError

            _kind, container, _state, _key = stack.pop()

            if not stack:
                result = container
                return

            parent = stack[-1]
            if parent[0] == "array":
                parent[1].append(container)
            else:
                parent[1][parent[3]] = container
                parent[3] = None

            parent[2] = "comma_or_end"

        while True:
            if not stack:
                if result is _MISSING:
                    self.skip_ws()
                    if self.i >= self.n:
                        raise _JSONError

                    c = self.s[self.i]

                    if c == "[":
                        self.i += 1
                        stack.append(["array", [], "first_value_or_end", None])
                        continue

                    if c == "{":
                        self.i += 1
                        stack.append(["object", {}, "first_key_or_end", None])
                        continue

                    result = self.parse_simple_value()
                    continue

                self.skip_ws()
                if self.i != self.n:
                    raise _JSONError
                return result

            ctx = stack[-1]
            kind = ctx[0]
            state = ctx[2]

            if kind == "array":
                if state in ("first_value_or_end", "value"):
                    self.skip_ws()
                    if self.i >= self.n:
                        raise _JSONError

                    c = self.s[self.i]

                    if c == "]":
                        if state == "first_value_or_end":
                            self.i += 1
                            close_top()
                            continue
                        raise _JSONError

                    if c == "[":
                        self.i += 1
                        stack.append(["array", [], "first_value_or_end", None])
                        continue

                    if c == "{":
                        self.i += 1
                        stack.append(["object", {}, "first_key_or_end", None])
                        continue

                    value = self.parse_simple_value()
                    ctx[1].append(value)
                    ctx[2] = "comma_or_end"
                    continue

                if state == "comma_or_end":
                    self.skip_ws()
                    if self.i >= self.n:
                        raise _JSONError

                    c = self.s[self.i]

                    if c == ",":
                        self.i += 1
                        ctx[2] = "value"
                        continue

                    if c == "]":
                        self.i += 1
                        close_top()
                        continue

                    raise _JSONError

                raise _JSONError

            if kind == "object":
                if state in ("first_key_or_end", "key"):
                    self.skip_ws()
                    if self.i >= self.n:
                        raise _JSONError

                    c = self.s[self.i]

                    if c == "}":
                        if state == "first_key_or_end":
                            self.i += 1
                            close_top()
                            continue
                        raise _JSONError

                    if c != '"':
                        raise _JSONError

                    ctx[3] = self.parse_string()
                    ctx[2] = "colon"
                    continue

                if state == "colon":
                    self.skip_ws()
                    if self.i >= self.n or self.s[self.i] != ":":
                        raise _JSONError
                    self.i += 1
                    ctx[2] = "value"
                    continue

                if state == "value":
                    self.skip_ws()
                    if self.i >= self.n:
                        raise _JSONError

                    c = self.s[self.i]

                    if c == "[":
                        self.i += 1
                        stack.append(["array", [], "first_value_or_end", None])
                        continue

                    if c == "{":
                        self.i += 1
                        stack.append(["object", {}, "first_key_or_end", None])
                        continue

                    value = self.parse_simple_value()
                    ctx[1][ctx[3]] = value
                    ctx[3] = None
                    ctx[2] = "comma_or_end"
                    continue

                if state == "comma_or_end":
                    self.skip_ws()
                    if self.i >= self.n:
                        raise _JSONError

                    c = self.s[self.i]

                    if c == ",":
                        self.i += 1
                        ctx[2] = "key"
                        continue

                    if c == "}":
                        self.i += 1
                        close_top()
                        continue

                    raise _JSONError

                raise _JSONError

            raise _JSONError


def parse(text: str):
    if not isinstance(text, str):
        return None

    try:
        return _Parser(text).parse_document()
    except (_JSONError, ValueError, OverflowError, IndexError, RecursionError):
        return None
