class _ParseError(Exception):
    pass


_WS = " \t\n\r"
_ESCAPES = {
    '"': '"', "\\": "\\", "/": "/", "b": "\b",
    "f": "\f", "n": "\n", "r": "\r", "t": "\t",
}


class _Parser:
    def __init__(self, text):
        self.s = text
        self.i = 0
        self.n = len(text)

    def skip_ws(self):
        while self.i < self.n and self.s[self.i] in _WS:
            self.i += 1

    def peek(self):
        if self.i < self.n:
            return self.s[self.i]
        return ""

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
        if c == "-" or c.isdigit():
            return self.parse_number()
        if self.s.startswith("true", self.i):
            self.i += 4
            return True
        if self.s.startswith("false", self.i):
            self.i += 5
            return False
        if self.s.startswith("null", self.i):
            self.i += 4
            return None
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
            value = self.parse_value()
            result[key] = value
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                continue
            if c == "}":
                self.i += 1
                return result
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
                continue
            if c == "]":
                self.i += 1
                return result
            raise _ParseError()

    def _hex4(self):
        if self.i + 4 > self.n:
            raise _ParseError()
        h = self.s[self.i:self.i + 4]
        for ch in h:
            if ch not in "0123456789abcdefABCDEF":
                raise _ParseError()
        self.i += 4
        return int(h, 16)

    def parse_string(self):
        self.expect('"')
        out = []
        while True:
            if self.i >= self.n:
                raise _ParseError()
            c = self.s[self.i]
            if c == '"':
                self.i += 1
                return "".join(out)
            if c == "\\":
                self.i += 1
                if self.i >= self.n:
                    raise _ParseError()
                e = self.s[self.i]
                self.i += 1
                if e in _ESCAPES:
                    out.append(_ESCAPES[e])
                elif e == "u":
                    cp = self._hex4()
                    if 0xD800 <= cp <= 0xDBFF and self.s.startswith("\\u", self.i):
                        save = self.i
                        self.i += 2
                        lo = self._hex4()
                        if 0xDC00 <= lo <= 0xDFFF:
                            cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                        else:
                            self.i = save
                    out.append(chr(cp))
                else:
                    raise _ParseError()
            elif ord(c) < 0x20:
                raise _ParseError()
            else:
                out.append(c)
                self.i += 1

    def parse_number(self):
        start = self.i
        is_float = False
        if self.peek() == "-":
            self.i += 1
        c = self.peek()
        if c == "0":
            self.i += 1
        elif c.isdigit() and c in "123456789":
            while self.peek().isdigit() and self.peek() in "0123456789":
                self.i += 1
        else:
            raise _ParseError()
        if self.peek() == ".":
            is_float = True
            self.i += 1
            if not (self.peek() and self.peek() in "0123456789"):
                raise _ParseError()
            while self.peek() and self.peek() in "0123456789":
                self.i += 1
        if self.peek() in ("e", "E") and self.peek():
            is_float = True
            self.i += 1
            if self.peek() in ("+", "-") and self.peek():
                self.i += 1
            if not (self.peek() and self.peek() in "0123456789"):
                raise _ParseError()
            while self.peek() and self.peek() in "0123456789":
                self.i += 1
        text = self.s[start:self.i]
        try:
            return float(text) if is_float else int(text)
        except ValueError:
            raise _ParseError()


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
    except (_ParseError, RecursionError):
        return None
