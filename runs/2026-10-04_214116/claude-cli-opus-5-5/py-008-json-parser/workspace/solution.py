class _ParseError(Exception):
    pass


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
_HEX = "0123456789abcdefABCDEF"
_DIGITS = "0123456789"


class _Parser:
    def __init__(self, text):
        self.s = text
        self.i = 0
        self.n = len(text)

    def skip_ws(self):
        s, i, n = self.s, self.i, self.n
        while i < n and s[i] in _WS:
            i += 1
        self.i = i

    def peek(self):
        return self.s[self.i] if self.i < self.n else ""

    def expect(self, ch):
        if self.peek() != ch:
            raise _ParseError()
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
        if c == "-" or (c != "" and c in _DIGITS):
            return self.parse_number()
        for word, val in (("true", True), ("false", False), ("null", None)):
            if self.s.startswith(word, self.i):
                self.i += len(word)
                return val
        raise _ParseError()

    def parse_object(self):
        self.expect("{")
        result = {}
        self.skip_ws()
        if self.peek() == "}":
            self.i += 1
            return result
        while True:
            self.skip_ws()
            if self.peek() != '"':
                raise _ParseError()
            key = self.parse_string()
            self.skip_ws()
            self.expect(":")
            result[key] = self.parse_value()
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
            elif c == "}":
                self.i += 1
                return result
            else:
                raise _ParseError()

    def parse_array(self):
        self.expect("[")
        result = []
        self.skip_ws()
        if self.peek() == "]":
            self.i += 1
            return result
        while True:
            result.append(self.parse_value())
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
            elif c == "]":
                self.i += 1
                return result
            else:
                raise _ParseError()

    def read_hex4(self):
        h = self.s[self.i:self.i + 4]
        if len(h) != 4 or any(ch not in _HEX for ch in h):
            raise _ParseError()
        self.i += 4
        return int(h, 16)

    def parse_string(self):
        self.expect('"')
        s, n = self.s, self.n
        out = []
        while True:
            if self.i >= n:
                raise _ParseError()
            c = s[self.i]
            if c == '"':
                self.i += 1
                return "".join(out)
            if c == "\\":
                self.i += 1
                if self.i >= n:
                    raise _ParseError()
                e = s[self.i]
                self.i += 1
                if e in _ESCAPES:
                    out.append(_ESCAPES[e])
                elif e == "u":
                    code = self.read_hex4()
                    if 0xD800 <= code <= 0xDBFF and s.startswith("\\u", self.i):
                        save = self.i
                        self.i += 2
                        low = self.read_hex4()
                        if 0xDC00 <= low <= 0xDFFF:
                            code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                        else:
                            self.i = save
                    out.append(chr(code))
                else:
                    raise _ParseError()
            elif ord(c) < 0x20:
                raise _ParseError()
            else:
                out.append(c)
                self.i += 1

    def parse_number(self):
        s, n = self.s, self.n
        start = self.i
        i = self.i
        if i < n and s[i] == "-":
            i += 1
        if i >= n:
            raise _ParseError()
        if s[i] == "0":
            i += 1
        elif s[i] in _DIGITS:
            while i < n and s[i] in _DIGITS:
                i += 1
        else:
            raise _ParseError()
        is_float = False
        if i < n and s[i] == ".":
            i += 1
            if i >= n or s[i] not in _DIGITS:
                raise _ParseError()
            while i < n and s[i] in _DIGITS:
                i += 1
            is_float = True
        if i < n and s[i] in "eE":
            i += 1
            if i < n and s[i] in "+-":
                i += 1
            if i >= n or s[i] not in _DIGITS:
                raise _ParseError()
            while i < n and s[i] in _DIGITS:
                i += 1
            is_float = True
        self.i = i
        token = s[start:i]
        return float(token) if is_float else int(token)


def parse(text: str):
    if not isinstance(text, str):
        return None
    p = _Parser(text)
    try:
        value = p.parse_value()
        p.skip_ws()
        if p.i != p.n:
            return None
        return value
    except (_ParseError, RecursionError, ValueError, OverflowError):
        return None
