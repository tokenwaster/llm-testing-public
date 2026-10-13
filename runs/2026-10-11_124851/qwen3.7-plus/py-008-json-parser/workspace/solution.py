class _Error:
    pass

_ERROR = _Error()

class _Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.length = len(text)

    def peek(self):
        if self.pos < self.length:
            return self.text[self.pos]
        return None

    def advance(self):
        c = self.text[self.pos]
        self.pos += 1
        return c

    def skip_whitespace(self):
        while self.pos < self.length and self.text[self.pos] in ' \t\n\r':
            self.pos += 1

    def expect(self, s):
        if self.text[self.pos:self.pos+len(s)] == s:
            self.pos += len(s)
            return True
        return False

    def parse(self):
        self.skip_whitespace()
        if self.pos >= self.length:
            return None
        value = self.parse_value()
        if value is _ERROR:
            return None
        self.skip_whitespace()
        if self.pos < self.length:
            return None
        return value

    def parse_value(self):
        self.skip_whitespace()
        if self.pos >= self.length:
            return _ERROR
        c = self.text[self.pos]
        if c == '"':
            return self.parse_string()
        elif c == '{':
            return self.parse_object()
        elif c == '[':
            return self.parse_array()
        elif c == 't':
            return self.parse_true()
        elif c == 'f':
            return self.parse_false()
        elif c == 'n':
            return self.parse_null()
        elif c == '-' or ('0' <= c <= '9'):
            return self.parse_number()
        else:
            return _ERROR

    def parse_string(self):
        if self.peek() != '"':
            return _ERROR
        self.advance()  # skip opening quote
        chars = []
        while True:
            if self.pos >= self.length:
                return _ERROR
            c = self.text[self.pos]
            if c == '"':
                self.pos += 1
                return ''.join(chars)
            elif c == '\\':
                self.pos += 1
                if self.pos >= self.length:
                    return _ERROR
                esc = self.text[self.pos]
                self.pos += 1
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
                    if self.pos + 4 > self.length:
                        return _ERROR
                    hex_str = self.text[self.pos:self.pos+4]
                    for h in hex_str:
                        if h not in '0123456789abcdefABCDEF':
                            return _ERROR
                    self.pos += 4
                    code_point = int(hex_str, 16)
                    # Handle surrogate pairs
                    if 0xD800 <= code_point <= 0xDBFF:
                        # High surrogate, expect low surrogate
                        if self.pos + 6 <= self.length and self.text[self.pos] == '\\' and self.text[self.pos+1] == 'u':
                            hex_str2 = self.text[self.pos+2:self.pos+6]
                            valid = True
                            for h in hex_str2:
                                if h not in '0123456789abcdefABCDEF':
                                    valid = False
                                    break
                            if valid:
                                low = int(hex_str2, 16)
                                if 0xDC00 <= low <= 0xDFFF:
                                    self.pos += 6
                                    code_point = 0x10000 + (code_point - 0xD800) * 0x400 + (low - 0xDC00)
                                else:
                                    return _ERROR
                            else:
                                return _ERROR
                        else:
                            return _ERROR
                    elif 0xDC00 <= code_point <= 0xDFFF:
                        # Lone low surrogate
                        return _ERROR
                    try:
                        chars.append(chr(code_point))
                    except (ValueError, OverflowError):
                        return _ERROR
                else:
                    return _ERROR
            elif ord(c) < 0x20:
                # Control characters are not allowed unescaped in JSON strings
                return _ERROR
            else:
                chars.append(c)
                self.pos += 1

    def parse_object(self):
        if self.peek() != '{':
            return _ERROR
        self.advance()
        result = {}
        self.skip_whitespace()
        if self.peek() == '}':
            self.advance()
            return result
        while True:
            self.skip_whitespace()
            if self.peek() != '"':
                return _ERROR
            key = self.parse_string()
            if key is _ERROR:
                return _ERROR
            self.skip_whitespace()
            if self.peek() != ':':
                return _ERROR
            self.advance()
            value = self.parse_value()
            if value is _ERROR:
                return _ERROR
            result[key] = value
            self.skip_whitespace()
            c = self.peek()
            if c == ',':
                self.advance()
                # Check for trailing comma
                self.skip_whitespace()
                if self.peek() == '}':
                    return _ERROR
            elif c == '}':
                self.advance()
                return result
            else:
                return _ERROR

    def parse_array(self):
        if self.peek() != '[':
            return _ERROR
        self.advance()
        result = []
        self.skip_whitespace()
        if self.peek() == ']':
            self.advance()
            return result
        while True:
            value = self.parse_value()
            if value is _ERROR:
                return _ERROR
            result.append(value)
            self.skip_whitespace()
            c = self.peek()
            if c == ',':
                self.advance()
                # Check for trailing comma
                self.skip_whitespace()
                if self.peek() == ']':
                    return _ERROR
            elif c == ']':
                self.advance()
                return result
            else:
                return _ERROR

    def parse_true(self):
        if self.text[self.pos:self.pos+4] == 'true':
            self.pos += 4
            return True
        return _ERROR

    def parse_false(self):
        if self.text[self.pos:self.pos+5] == 'false':
            self.pos += 5
            return False
        return _ERROR

    def parse_null(self):
        if self.text[self.pos:self.pos+4] == 'null':
            self.pos += 4
            return None
        return _ERROR

    def parse_number(self):
        start = self.pos
        is_float = False

        # Optional minus
        if self.peek() == '-':
            self.advance()

        # Integer part
        if self.pos >= self.length:
            return _ERROR
        if self.text[self.pos] == '0':
            self.advance()
            # No leading zeros allowed: next char must not be a digit
            if self.pos < self.length and '0' <= self.text[self.pos] <= '9':
                return _ERROR
        elif '1' <= self.text[self.pos] <= '9':
            self.advance()
            while self.pos < self.length and '0' <= self.text[self.pos] <= '9':
                self.advance()
        else:
            return _ERROR

        # Fraction
        if self.pos < self.length and self.text[self.pos] == '.':
            is_float = True
            self.advance()
            if self.pos >= self.length or not ('0' <= self.text[self.pos] <= '9'):
                return _ERROR
            while self.pos < self.length and '0' <= self.text[self.pos] <= '9':
                self.advance()

        # Exponent
        if self.pos < self.length and self.text[self.pos] in 'eE':
            is_float = True
            self.advance()
            if self.pos < self.length and self.text[self.pos] in '+-':
                self.advance()
            if self.pos >= self.length or not ('0' <= self.text[self.pos] <= '9'):
                return _ERROR
            while self.pos < self.length and '0' <= self.text[self.pos] <= '9':
                self.advance()

        num_str = self.text[start:self.pos]
        try:
            if is_float:
                return float(num_str)
            else:
                return int(num_str)
        except ValueError:
            return _ERROR


def parse(text: str):
    if not isinstance(text, str):
        return None
    try:
        p = _Parser(text)
        return p.parse()
    except Exception:
        return None
