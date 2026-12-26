def parse(text: str):
    if not isinstance(text, str):
        return None
    try:
        p = _Parser(text)
        p.skip_ws()
        if p.pos >= len(p.text):
            return None
        result, p.pos = p.parse_value()
        p.skip_ws()
        if p.pos != len(p.text):
            return None
        return result
    except Exception:
        return None


class _Parser:
    _DIGITS = frozenset('0123456789')
    _HEX = frozenset('0123456789abcdefABCDEF')
    _WS = frozenset(' \t\n\r')

    def __init__(self, text):
        self.text = text
        self.pos = 0

    def skip_ws(self):
        n = len(self.text)
        while self.pos < n and self.text[self.pos] in self._WS:
            self.pos += 1

    def is_digit(self, c):
        return c in self._DIGITS

    def parse_value(self):
        self.skip_ws()
        n = len(self.text)
        if self.pos >= n:
            raise ValueError("unexpected end of input")
        c = self.text[self.pos]
        if c == '{':
            return self.parse_object()
        if c == '[':
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == '-' or self.is_digit(c):
            return self.parse_number()
        if c == 't' or c == 'f':
            return self.parse_bool()
        if c == 'n':
            return self.parse_null()
        raise ValueError("unexpected character: %r" % c)

    def parse_object(self):
        n = len(self.text)
        self.pos += 1  # consume '{'
        obj = {}
        self.skip_ws()
        if self.pos < n and self.text[self.pos] == '}':
            self.pos += 1
            return obj
        while True:
            self.skip_ws()
            if self.pos >= n or self.text[self.pos] != '"':
                raise ValueError("expected string key")
            key = self.parse_string()
            self.skip_ws()
            if self.pos >= n or self.text[self.pos] != ':':
                raise ValueError("expected ':'")
            self.pos += 1  # consume ':'
            value, self.pos = self.parse_value()
            obj[key] = value
            self.skip_ws()
            if self.pos >= n:
                raise ValueError("unterminated object")
            c = self.text[self.pos]
            if c == ',':
                self.pos += 1
                continue
            if c == '}':
                self.pos += 1
                return obj
            raise ValueError("expected ',' or '}'")

    def parse_array(self):
        n = len(self.text)
        self.pos += 1  # consume '['
        arr = []
        self.skip_ws()
        if self.pos < n and self.text[self.pos] == ']':
            self.pos += 1
            return arr
        while True:
            value, self.pos = self.parse_value()
            arr.append(value)
            self.skip_ws()
            if self.pos >= n:
                raise ValueError("unterminated array")
            c = self.text[self.pos]
            if c == ',':
                self.pos += 1
                continue
            if c == ']':
                self.pos += 1
                return arr
            raise ValueError("expected ',' or ']'")

    def parse_string(self):
        n = len(self.text)
        self.pos += 1  # consume opening '"'
        chars = []
        while True:
            if self.pos >= n:
                raise ValueError("unterminated string")
            c = self.text[self.pos]
            if c == '"':
                self.pos += 1
                return ''.join(chars)
            if c == '\\':
                self.pos += 1
                if self.pos >= n:
                    raise ValueError("unterminated escape")
                esc = self.text[self.pos]
                if esc == '"':
                    chars.append('"')
                elif esc == '\\':
                    chars.append('\\')
                elif esc == '/':
                    chars.append('/')
                elif esc == 'b':
                    chars.append('\b')
                elif esc == 'f':
                    chars.append('\f')
                elif esc == 'n':
                    chars.append('\n')
                elif esc == 'r':
                    chars.append('\r')
                elif esc == 't':
                    chars.append('\t')
                elif esc == 'u':
                    chars.append(self.parse_unicode_escape())
                else:
                    raise ValueError("invalid escape sequence")
            elif c == '\n' or c == '\r':
                raise ValueError("unterminated string: unescaped control char")
            else:
                chars.append(c)
                self.pos += 1

    def parse_unicode_escape(self):
        n = len(self.text)
        hexdigits = self.text[self.pos + 1:self.pos + 5]
        if len(hexdigits) != 4 or any(ch not in self._HEX for ch in hexdigits):
            raise ValueError("invalid \\u escape")
        code = int(hexdigits, 16)
        rest = self.text[self.pos + 5:]
        if len(rest) >= 6 and rest[0] == '\\' and rest[1] == 'u':
            low = rest[2:6]
            if len(low) == 4 and all(ch in self._HEX for ch in low):
                code2 = int(low, 16)
                if 0xDC00 <= code2 <= 0xDFFF:
                    combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                    self.pos += 11
                    return chr(combined)
        self.pos += 5
        return chr(code)

    def parse_number(self):
        n = len(self.text)
        start = self.pos
        is_float = False
        if self.pos < n and self.text[self.pos] == '-':
            self.pos += 1
        if self.pos >= n:
            raise ValueError("invalid number")
        c = self.text[self.pos]
        if c == '0':
            self.pos += 1
        elif self.is_digit(c):
            self.pos += 1
            while self.pos < n and self.is_digit(self.text[self.pos]):
                self.pos += 1
        else:
            raise ValueError("invalid number")
        if self.pos < n and self.text[self.pos] == '.':
            is_float = True
            self.pos += 1
            if self.pos >= n or not self.is_digit(self.text[self.pos]):
                raise ValueError("invalid fraction")
            while self.pos < n and self.is_digit(self.text[self.pos]):
                self.pos += 1
        if self.pos < n and self.text[self.pos] in 'eE':
            is_float = True
            self.pos += 1
            if self.pos < n and self.text[self.pos] in '+-':
                self.pos += 1
            if self.pos >= n or not self.is_digit(self.text[self.pos]):
                raise ValueError("invalid exponent")
            while self.pos < n and self.is_digit(self.text[self.pos]):
                self.pos += 1
        num_str = self.text[start:self.pos]
        if is_float:
            return float(num_str)
        return int(num_str)

    def parse_bool(self):
        if self.text[self.pos:self.pos + 4] == 'true':
            self.pos += 4
            return True
        if self.text[self.pos:self.pos + 5] == 'false':
            self.pos += 5
            return False
        raise ValueError("invalid literal")

    def parse_null(self):
        if self.text[self.pos:self.pos + 4] == 'null':
            self.pos += 4
            return None
        raise ValueError("invalid literal")
