class _JSONParseError(Exception):
    pass


class _Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.n = len(text)

    def peek(self):
        if self.pos < self.n:
            return self.text[self.pos]
        return None

    def skip_ws(self):
        while self.pos < self.n and self.text[self.pos] in " \t\n\r":
            self.pos += 1

    def parse_value(self):
        self.skip_ws()
        if self.pos >= self.n:
            raise _JSONParseError()
        c = self.text[self.pos]
        if c == "{":
            return self.parse_object()
        if c == "[":
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == "-" or ("0" <= c <= "9"):
            return self.parse_number()
        if self.text.startswith("true", self.pos):
            self.pos += 4
            return True
        if self.text.startswith("false", self.pos):
            self.pos += 5
            return False
        if self.text.startswith("null", self.pos):
            self.pos += 4
            return None
        raise _JSONParseError()

    def parse_object(self):
        self.pos += 1
        self.skip_ws()
        obj = {}
        if self.peek() == "}":
            self.pos += 1
            return obj
        while True:
            self.skip_ws()
            if self.peek() != '"':
                raise _JSONParseError()
            key = self.parse_string()
            self.skip_ws()
            if self.peek() != ":":
                raise _JSONParseError()
            self.pos += 1
            obj[key] = self.parse_value()
            self.skip_ws()
            c = self.peek()
            if c == "}":
                self.pos += 1
                return obj
            if c == ",":
                self.pos += 1
                self.skip_ws()
                if self.peek() == "}":
                    raise _JSONParseError()
                continue
            raise _JSONParseError()

    def parse_array(self):
        self.pos += 1
        self.skip_ws()
        arr = []
        if self.peek() == "]":
            self.pos += 1
            return arr
        while True:
            arr.append(self.parse_value())
            self.skip_ws()
            c = self.peek()
            if c == "]":
                self.pos += 1
                return arr
            if c == ",":
                self.pos += 1
                self.skip_ws()
                if self.peek() == "]":
                    raise _JSONParseError()
                continue
            raise _JSONParseError()

    def parse_string(self):
        self.pos += 1
        chars = []
        while self.pos < self.n:
            c = self.text[self.pos]
            if c == '"':
                self.pos += 1
                return "".join(chars)
            if c == "\\":
                self.pos += 1
                if self.pos >= self.n:
                    raise _JSONParseError()
                e = self.text[self.pos]
                self.pos += 1
                escapes = {
                    '"': '"',
                    "\\": "\\",
                    "/": "/",
                    "b": "\b",
                    "f": "\f",
                    "n": "\n",
                    "r": "\r",
                    "t": "\t",
                }
                if e in escapes:
                    chars.append(escapes[e])
                elif e == "u":
                    if self.pos + 4 > self.n:
                        raise _JSONParseError()
                    hexstr = self.text[self.pos : self.pos + 4]
                    if any(ch not in "0123456789abcdefABCDEF" for ch in hexstr):
                        raise _JSONParseError()
                    chars.append(chr(int(hexstr, 16)))
                    self.pos += 4
                else:
                    raise _JSONParseError()
            elif ord(c) < 0x20:
                raise _JSONParseError()
            else:
                chars.append(c)
                self.pos += 1
        raise _JSONParseError()

    def parse_number(self):
        start = self.pos
        if self.peek() == "-":
            self.pos += 1
        if self.peek() is None or not ("0" <= self.text[self.pos] <= "9"):
            raise _JSONParseError()
        if self.text[self.pos] == "0":
            self.pos += 1
            if self.peek() is not None and "0" <= self.text[self.pos] <= "9":
                raise _JSONParseError()
        else:
            while self.peek() is not None and "0" <= self.text[self.pos] <= "9":
                self.pos += 1
        is_float = False
        if self.peek() == ".":
            is_float = True
            self.pos += 1
            if self.peek() is None or not ("0" <= self.text[self.pos] <= "9"):
                raise _JSONParseError()
            while self.peek() is not None and "0" <= self.text[self.pos] <= "9":
                self.pos += 1
        if self.peek() in ("e", "E"):
            is_float = True
            self.pos += 1
            if self.peek() in ("+", "-"):
                self.pos += 1
            if self.peek() is None or not ("0" <= self.text[self.pos] <= "9"):
                raise _JSONParseError()
            while self.peek() is not None and "0" <= self.text[self.pos] <= "9":
                self.pos += 1
        numstr = self.text[start : self.pos]
        if is_float:
            return float(numstr)
        return int(numstr)


def parse(text: str):
    if not isinstance(text, str):
        return None
    parser = _Parser(text)
    try:
        result = parser.parse_value()
        parser.skip_ws()
        if parser.pos != parser.n:
            return None
        return result
    except _JSONParseError:
        return None
