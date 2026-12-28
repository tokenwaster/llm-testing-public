DIGITS = '0123456789'
HEXDIGITS = '0123456789abcdefABCDEF'
WHITESPACE = ' \t\n\r'


class _ParseError(Exception):
    pass


class _Parser:
    def __init__(self, text):
        self.text = text
        self.i = 0
        self.n = len(text)

    def peek(self):
        if self.i >= self.n:
            return None
        return self.text[self.i]

    def next_char(self):
        if self.i >= self.n:
            return None
        c = self.text[self.i]
        self.i += 1
        return c

    def expect(self, ch):
        if self.next_char() != ch:
            raise _ParseError()

    def skip_ws(self):
        while self.i < self.n and self.text[self.i] in WHITESPACE:
            self.i += 1

    def parse_value(self):
        self.skip_ws()
        if self.i >= self.n:
            raise _ParseError()
        c = self.text[self.i]
        if c == '{':
            return self.parse_object()
        if c == '[':
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == 't':
            return self.parse_true()
        if c == 'f':
            return self.parse_false()
        if c == 'n':
            return self.parse_null()
        if c == '-' or c in DIGITS:
            return self.parse_number()
        raise _ParseError()

    def parse_object(self):
        self.expect('{')
        self.skip_ws()
        result = {}
        if self.peek() == '}':
            self.next_char()
            return result
        while True:
            self.skip_ws()
            if self.peek() != '"':
                raise _ParseError()
            key = self.parse_string()
            self.skip_ws()
            self.expect(':')
            self.skip_ws()
            result[key] = self.parse_value()
            self.skip_ws()
            c = self.peek()
            if c == ',':
                self.next_char()
                self.skip_ws()
                if self.peek() == '}':
                    raise _ParseError()
                continue
            if c == '}':
                self.next_char()
                return result
            raise _ParseError()

    def parse_array(self):
        self.expect('[')
        self.skip_ws()
        result = []
        if self.peek() == ']':
            self.next_char()
            return result
        while True:
            self.skip_ws()
            result.append(self.parse_value())
            self.skip_ws()
            c = self.peek()
            if c == ',':
                self.next_char()
                self.skip_ws()
                if self.peek() == ']':
                    raise _ParseError()
                continue
            if c == ']':
                self.next_char()
                return result
            raise _ParseError()

    def parse_string(self):
        self.expect('"')
        chars = []
        while True:
            if self.i >= self.n:
                raise _ParseError()
            c = self.text[self.i]
            self.i += 1
            if c == '"':
                return ''.join(chars)
            if c == '\\':
                if self.i >= self.n:
                    raise _ParseError()
                esc = self.text[self.i]
                self.i += 1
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
                    if self.i + 4 > self.n:
                        raise _ParseError()
                    hex_str = self.text[self.i:self.i + 4]
                    self.i += 4
                    if not all(ch in HEXDIGITS for ch in hex_str):
                        raise _ParseError()
                    code = int(hex_str, 16)
                    if (0xD800 <= code <= 0xDBFF
                            and self.i + 6 <= self.n
                            and self.text[self.i:self.i + 2] == '\\u'):
                        low_hex = self.text[self.i + 2:self.i + 6]
                        if all(ch in HEXDIGITS for ch in low_hex):
                            low = int(low_hex, 16)
                            if 0xDC00 <= low <= 0xDFFF:
                                self.i += 6
                                code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                    chars.append(chr(code))
                else:
                    raise _ParseError()
            else:
                if ord(c) < 0x20:
                    raise _ParseError()
                chars.append(c)

    def parse_true(self):
        if self.text[self.i:self.i + 4] == 'true':
            self.i += 4
            return True
        raise _ParseError()

    def parse_false(self):
        if self.text[self.i:self.i + 5] == 'false':
            self.i += 5
            return False
        raise _ParseError()

    def parse_null(self):
        if self.text[self.i:self.i + 4] == 'null':
            self.i += 4
            return None
        raise _ParseError()

    def parse_number(self):
        start = self.i
        if self.text[self.i] == '-':
            self.i += 1
        if self.i >= self.n or self.text[self.i] not in DIGITS:
            raise _ParseError()
        if self.text[self.i] == '0':
            self.i += 1
            if self.i < self.n and self.text[self.i] in DIGITS:
                raise _ParseError()
        else:
            while self.i < self.n and self.text[self.i] in DIGITS:
                self.i += 1
        has_frac = False
        if self.i < self.n and self.text[self.i] == '.':
            has_frac = True
            self.i += 1
            if self.i >= self.n or self.text[self.i] not in DIGITS:
                raise _ParseError()
            while self.i < self.n and self.text[self.i] in DIGITS:
                self.i += 1
        has_exp = False
        if self.i < self.n and self.text[self.i] in 'eE':
            has_exp = True
            self.i += 1
            if self.i < self.n and self.text[self.i] in '+-':
                self.i += 1
            if self.i >= self.n or self.text[self.i] not in DIGITS:
                raise _ParseError()
            while self.i < self.n and self.text[self.i] in DIGITS:
                self.i += 1
        num_str = self.text[start:self.i]
        if has_frac or has_exp:
            return float(num_str)
        return int(num_str)


def parse(text: str):
    try:
        parser = _Parser(text)
        result = parser.parse_value()
        parser.skip_ws()
        if parser.i != parser.n:
            return None
        return result
    except _ParseError:
        return None
