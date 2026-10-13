class ParseError(Exception):
    pass


_DIGITS = frozenset('0123456789')


def _is_digit(c):
    return c in _DIGITS


class Parser:
    def __init__(self, text):
        self.text = text
        self.n = len(text)
        self.pos = 0

    def skip_ws(self):
        while self.pos < self.n:
            c = self.text[self.pos]
            if c in ' \t\n\r':
                self.pos += 1
            else:
                break

    def parse_value(self):
        self.skip_ws()
        if self.pos >= self.n:
            raise ParseError("unexpected end of input")
        c = self.text[self.pos]
        if c == '"':
            return self.parse_string()
        if c == '{':
            return self.parse_object()
        if c == '[':
            return self.parse_array()
        if c == 't':
            if self._match_keyword('true'):
                return True
            raise ParseError("invalid token")
        if c == 'f':
            if self._match_keyword('false'):
                return False
            raise ParseError("invalid token")
        if c == 'n':
            if self._match_keyword('null'):
                return None
            raise ParseError("invalid token")
        if c == '-' or _is_digit(c):
            return self.parse_number()
        raise ParseError("invalid token")

    def _match_keyword(self, kw):
        end = self.pos + len(kw)
        if self.n - self.pos >= len(kw) and self.text[self.pos:end] == kw:
            self.pos = end
            return True
        return False

    def parse_string(self):
        self.pos += 1  # consume opening quote
        out = []
        while self.pos < self.n:
            c = self.text[self.pos]
            if c == '"':
                self.pos += 1
                return ''.join(out)
            if c == '\\':
                self.pos += 1
                if self.pos >= self.n:
                    raise ParseError("unterminated escape")
                e = self.text[self.pos]
                simple = {'"': '"', '\\': '\\', '/': '/',
                          'b': '\b', 'f': '\f', 'n': '\n',
                          'r': '\r', 't': '\t'}
                if e in simple:
                    out.append(simple[e])
                    self.pos += 1
                elif e == 'u':
                    if self.n - self.pos < 4:
                        raise ParseError("bad unicode escape")
                    try:
                        code = int(self.text[self.pos + 1:self.pos + 5], 16)
                    except ValueError:
                        raise ParseError("bad unicode escape")
                    self.pos += 5
                    if 0xD800 <= code <= 0xDBFF:
                        if self.pos >= self.n or self.text[self.pos] != '\\':
                            raise ParseError("missing low surrogate")
                        self.pos += 1
                        if self.pos >= self.n or self.text[self.pos] != 'u':
                            raise ParseError("missing low surrogate")
                        self.pos += 1
                        if self.n - self.pos < 4:
                            raise ParseError("bad unicode escape")
                        try:
                            code2 = int(self.text[self.pos + 1:self.pos + 5], 16)
                        except ValueError:
                            raise ParseError("bad unicode escape")
                        self.pos += 5
                        if not (0xDC00 <= code2 <= 0xDFFF):
                            raise ParseError("bad low surrogate")
                        code = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                    out.append(chr(code))
                else:
                    raise ParseError("invalid escape")
            elif c in ' \t\n\r':
                raise ParseError("literal control character in string")
            else:
                out.append(c)
                self.pos += 1
        raise ParseError("unterminated string")

    def parse_number(self):
        start = self.pos
        if self.text[self.pos] == '-':
            self.pos += 1
        if self.pos >= self.n or not _is_digit(self.text[self.pos]):
            raise ParseError("invalid number")
        if self.text[self.pos] == '0':
            self.pos += 1
            frac = exp = False
            if self.pos < self.n and self.text[self.pos] == '.':
                self.pos += 1
                if self.pos >= self.n or not _is_digit(self.text[self.pos]):
                    raise ParseError("invalid fraction")
                while self.pos < self.n and _is_digit(self.text[self.pos]):
                    self.pos += 1
                frac = True
            if self.pos < self.n and self.text[self.pos] in 'eE':
                self.pos += 1
                if self.pos < self.n and self.text[self.pos] in '+-':
                    self.pos += 1
                if self.pos >= self.n or not _is_digit(self.text[self.pos]):
                    raise ParseError("invalid exponent")
                while self.pos < self.n and _is_digit(self.text[self.pos]):
                    self.pos += 1
                exp = True
            if not frac and not exp:
                return 0
        else:
            while self.pos < self.n and _is_digit(self.text[self.pos]):
                self.pos += 1
            frac = exp = False
            if self.pos < self.n and self.text[self.pos] == '.':
                self.pos += 1
                if self.pos >= self.n or not _is_digit(self.text[self.pos]):
                    raise ParseError("invalid fraction")
                while self.pos < self.n and _is_digit(self.text[self.pos]):
                    self.pos += 1
                frac = True
            if self.pos < self.n and self.text[self.pos] in 'eE':
                self.pos += 1
                if self.pos < self.n and self.text[self.pos] in '+-':
                    self.pos += 1
                if self.pos >= self.n or not _is_digit(self.text[self.pos]):
                    raise ParseError("invalid exponent")
                while self.pos < self.n and _is_digit(self.text[self.pos]):
                    self.pos += 1
                exp = True
        s = self.text[start:self.pos]
        if frac or exp:
            return float(s)
        return int(s)

    def parse_array(self):
        self.pos += 1  # consume '['
        result = []
        self.skip_ws()
        if self.pos < self.n and self.text[self.pos] == ']':
            self.pos += 1
            return result
        while True:
            result.append(self.parse_value())
            self.skip_ws()
            if self.pos >= self.n:
                raise ParseError("unterminated array")
            c = self.text[self.pos]
            if c == ',':
                self.pos += 1
                continue
            if c == ']':
                self.pos += 1
                return result
            raise ParseError("expected ',' or ']'")

    def parse_object(self):
        self.pos += 1  # consume '{'
        result = {}
        self.skip_ws()
        if self.pos < self.n and self.text[self.pos] == '}':
            self.pos += 1
            return result
        while True:
            self.skip_ws()
            if self.pos >= self.n or self.text[self.pos] != '"':
                raise ParseError("expected string key")
            key = self.parse_string()
            self.skip_ws()
            if self.pos >= self.n or self.text[self.pos] != ':':
                raise ParseError("expected ':'")
            self.pos += 1
            value = self.parse_value()
            result[key] = value
            self.skip_ws()
            if self.pos >= self.n:
                raise ParseError("unterminated object")
            c = self.text[self.pos]
            if c == ',':
                self.pos += 1
                continue
            if c == '}':
                self.pos += 1
                return result
            raise ParseError("expected ',' or '}'")


def parse(text):
    if not isinstance(text, str):
        return None
    try:
        p = Parser(text)
        value = p.parse_value()
        p.skip_ws()
        if p.pos != p.n:
            return None
        return value
    except Exception:
        return None
