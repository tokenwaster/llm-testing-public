class _ParseError(Exception):
    pass


class _Parser:
    def __init__(self, text):
        self.text = text
        self.n = len(text)
        self.pos = 0

    def skip_ws(self):
        while self.pos < self.n and self.text[self.pos] in " \t\n\r":
            self.pos += 1

    def peek(self):
        if self.pos < self.n:
            return self.text[self.pos]
        return None

    def parse_value(self):
        self.skip_ws()
        c = self.peek()
        if c is None:
            raise _ParseError("unexpected end of input")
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
        if c == "-" or c.isdigit():
            return self.parse_number()
        raise _ParseError(f"unexpected character {c!r}")

    def parse_literal(self, word, value):
        if self.text.startswith(word, self.pos):
            self.pos += len(word)
            return value
        raise _ParseError("invalid literal")

    def parse_number(self):
        start = self.pos
        if self.peek() == "-":
            self.pos += 1
            if self.pos >= self.n:
                raise _ParseError("invalid number")

        # Integer part
        c = self.peek()
        if c == "0":
            self.pos += 1
            # Leading zeros are not allowed
            if self.pos < self.n and self.text[self.pos].isdigit():
                raise _ParseError("leading zero in number")
        elif c is not None and "1" <= c <= "9":
            self.pos += 1
            while self.pos < self.n and self.text[self.pos].isdigit():
                self.pos += 1
        else:
            raise _ParseError("invalid number")

        is_float = False

        # Fraction part
        if self.peek() == ".":
            is_float = True
            self.pos += 1
            if self.pos >= self.n or not self.text[self.pos].isdigit():
                raise _ParseError("invalid fraction")
            while self.pos < self.n and self.text[self.pos].isdigit():
                self.pos += 1

        # Exponent part
        if self.peek() in ("e", "E"):
            is_float = True
            self.pos += 1
            if self.peek() in ("+", "-"):
                self.pos += 1
            if self.pos >= self.n or not self.text[self.pos].isdigit():
                raise _ParseError("invalid exponent")
            while self.pos < self.n and self.text[self.pos].isdigit():
                self.pos += 1

        token = self.text[start:self.pos]
        try:
            return float(token) if is_float else int(token)
        except ValueError:
            raise _ParseError("invalid number")

    def _parse_hex4(self):
        if self.pos + 4 > self.n:
            raise _ParseError("invalid unicode escape")
        hex_digits = self.text[self.pos:self.pos + 4]
        for ch in hex_digits:
            if ch not in "0123456789abcdefABCDEF":
                raise _ParseError("invalid unicode escape")
        self.pos += 4
        return int(hex_digits, 16)

    def parse_string(self):
        # Assumes current char is opening quote
        self.pos += 1
        result = []
        while True:
            if self.pos >= self.n:
                raise _ParseError("unterminated string")
            c = self.text[self.pos]
            self.pos += 1
            if c == '"':
                return "".join(result)
            if c == "\\":
                if self.pos >= self.n:
                    raise _ParseError("unterminated escape")
                esc = self.text[self.pos]
                self.pos += 1
                if esc == '"':
                    result.append('"')
                elif esc == "\\":
                    result.append("\\")
                elif esc == "/":
                    result.append("/")
                elif esc == "b":
                    result.append("\b")
                elif esc == "f":
                    result.append("\f")
                elif esc == "n":
                    result.append("\n")
                elif esc == "r":
                    result.append("\r")
                elif esc == "t":
                    result.append("\t")
                elif esc == "u":
                    code = self._parse_hex4()
                    # Combine surrogate pairs
                    if 0xD800 <= code <= 0xDBFF:
                        # High surrogate: look for following \uXXXX low surrogate
                        if self.pos + 1 < self.n and self.text[self.pos] == "\\" and self.text[self.pos + 1] == "u":
                            saved = self.pos
                            self.pos += 2
                            try:
                                low = self._parse_hex4()
                            except _ParseError:
                                self.pos = saved
                                result.append(chr(code))
                            else:
                                if 0xDC00 <= low <= 0xDFFF:
                                    combined = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                                    result.append(chr(combined))
                                else:
                                    self.pos = saved
                                    result.append(chr(code))
                        else:
                            result.append(chr(code))
                    else:
                        result.append(chr(code))
                else:
                    raise _ParseError("invalid escape")
            elif ord(c) < 0x20:
                raise _ParseError("control character in string")
            else:
                result.append(c)

    def parse_array(self):
        self.pos += 1  # '['
        arr = []
        self.skip_ws()
        if self.peek() == "]":
            self.pos += 1
            return arr
        while True:
            value = self.parse_value()
            arr.append(value)
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.pos += 1
                self.skip_ws()
                if self.peek() == "]":
                    raise _ParseError("trailing comma in array")
                continue
            elif c == "]":
                self.pos += 1
                return arr
            else:
                raise _ParseError("expected ',' or ']' in array")

    def parse_object(self):
        self.pos += 1  # '{'
        obj = {}
        self.skip_ws()
        if self.peek() == "}":
            self.pos += 1
            return obj
        while True:
            self.skip_ws()
            if self.peek() != '"':
                raise _ParseError("expected string key in object")
            key = self.parse_string()
            self.skip_ws()
            if self.peek() != ":":
                raise _ParseError("expected ':' in object")
            self.pos += 1
            value = self.parse_value()
            obj[key] = value
            self.skip_ws()
            c = self.peek()
            if c == ",":
                self.pos += 1
                self.skip_ws()
                if self.peek() == "}":
                    raise _ParseError("trailing comma in object")
                continue
            elif c == "}":
                self.pos += 1
                return obj
            else:
                raise _ParseError("expected ',' or '}' in object")


def parse(text: str):
    if not isinstance(text, str):
        return None
    try:
        parser = _Parser(text)
        parser.skip_ws()
        if parser.pos >= parser.n:
            return None
        value = parser.parse_value()
        parser.skip_ws()
        if parser.pos != parser.n:
            return None
        return value
    except Exception:
        return None
