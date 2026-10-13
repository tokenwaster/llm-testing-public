_WS = frozenset(" \t\n\r")
_DIGITS = frozenset("0123456789")
_HEX = frozenset("0123456789abcdefABCDEF")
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


class _Invalid(Exception):
    pass


class _Parser:
    def __init__(self, text):
        self.s = text
        self.n = len(text)
        self.i = 0

    def skip_ws(self):
        while self.i < self.n and self.s[self.i] in _WS:
            self.i += 1

    def peek(self):
        return self.s[self.i] if self.i < self.n else ""

    def expect(self, ch):
        if self.peek() != ch:
            raise _Invalid
        self.i += 1

    def parse_value(self):
        self.skip_ws()
        c = self.peek()
        if c == "{":
            return self.parse_object()
        if c == "[":
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == "t":
            return self.parse_literal("true", True)
        if c == "f":
            return self.parse_literal("false", False)
        if c == "n":
            return self.parse_literal("null", None)
        if c == "-" or c in _DIGITS:
            return self.parse_number()
        raise _Invalid

    def parse_literal(self, word, value):
        if not self.s.startswith(word, self.i):
            raise _Invalid
        self.i += len(word)
        return value

    def parse_number(self):
        s, n = self.s, self.n
        start = i = self.i
        if i < n and s[i] == "-":
            i += 1
        if i < n and s[i] == "0":
            i += 1
        elif i < n and s[i] in _DIGITS:
            while i < n and s[i] in _DIGITS:
                i += 1
        else:
            raise _Invalid
        is_float = False
        if i < n and s[i] == ".":
            i += 1
            if not (i < n and s[i] in _DIGITS):
                raise _Invalid
            while i < n and s[i] in _DIGITS:
                i += 1
            is_float = True
        if i < n and s[i] in "eE":
            i += 1
            if i < n and s[i] in "+-":
                i += 1
            if not (i < n and s[i] in _DIGITS):
                raise _Invalid
            while i < n and s[i] in _DIGITS:
                i += 1
            is_float = True
        token = s[start:i]
        self.i = i
        return float(token) if is_float else int(token)

    def _hex4(self, pos):
        digits = self.s[pos:pos + 4]
        if len(digits) != 4 or any(ch not in _HEX for ch in digits):
            raise _Invalid
        return int(digits, 16)

    def parse_string(self):
        s, n = self.s, self.n
        self.expect('"')
        out = []
        i = self.i
        while True:
            if i >= n:
                raise _Invalid
            c = s[i]
            if c == '"':
                i += 1
                break
            if c == "\\":
                i += 1
                if i >= n:
                    raise _Invalid
                e = s[i]
                if e == "u":
                    code = self._hex4(i + 1)
                    i += 5
                    if 0xD800 <= code <= 0xDBFF and s.startswith("\\u", i):
                        low = self._hex4(i + 2)
                        if 0xDC00 <= low <= 0xDFFF:
                            code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                            i += 6
                    out.append(chr(code))
                elif e in _ESCAPES:
                    out.append(_ESCAPES[e])
                    i += 1
                else:
                    raise _Invalid
            elif ord(c) < 0x20:
                raise _Invalid
            else:
                out.append(c)
                i += 1
        self.i = i
        return "".join(out)

    def parse_array(self):
        self.expect("[")
        items = []
        self.skip_ws()
        if self.peek() == "]":
            self.i += 1
            return items
        while True:
            items.append(self.parse_value())
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
            elif c == "]":
                self.i += 1
                return items
            else:
                raise _Invalid

    def parse_object(self):
        self.expect("{")
        obj = {}
        self.skip_ws()
        if self.peek() == "}":
            self.i += 1
            return obj
        while True:
            self.skip_ws()
            if self.peek() != '"':
                raise _Invalid
            key = self.parse_string()
            self.skip_ws()
            self.expect(":")
            obj[key] = self.parse_value()
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
            elif c == "}":
                self.i += 1
                return obj
            else:
                raise _Invalid


def parse(text: str):
    parser = _Parser(text)
    try:
        value = parser.parse_value()
        parser.skip_ws()
        if parser.i != parser.n:
            return None
        return value
    except (_Invalid, RecursionError):
        return None
