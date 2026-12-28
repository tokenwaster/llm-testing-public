class _JSONError(Exception):
    pass

class _Parser:
    def __init__(self, text):
        self.text = text
        self.i = 0

    def skip_whitespace(self):
        while self.i < len(self.text) and self.text[self.i] in ' \t\n\r':
            self.i += 1

    def parse_value(self):
        self.skip_whitespace()
        if self.i >= len(self.text):
            raise _JSONError("Unexpected end of input")
        c = self.text[self.i]
        if c == '{':
            return self.parse_object()
        elif c == '[':
            return self.parse_array()
        elif c == '"':
            return self.parse_string()
        elif c == 't':
            if self.text[self.i:self.i + 4] == 'true':
                self.i += 4
                return True
            else:
                raise _JSONError("Invalid literal 'true'")
        elif c == 'f':
            if self.text[self.i:self.i + 5] == 'false':
                self.i += 5
                return False
            else:
                raise _JSONError("Invalid literal 'false'")
        elif c == 'n':
            if self.text[self.i:self.i + 4] == 'null':
                self.i += 4
                return None
            else:
                raise _JSONError("Invalid literal 'null'")
        elif c == '-' or ('0' <= c <= '9'):
            return self.parse_number()
        else:
            raise _JSONError("Unexpected character: " + c)

    def parse_object(self):
        self.i += 1  # consume '{'
        self.skip_whitespace()
        obj = {}
        while True:
            if self.i >= len(self.text):
                raise _JSONError("Unterminated object")
            c = self.text[self.i]
            if c == '}':
                self.i += 1
                self.skip_whitespace()
                return obj
            if c != '"':
                raise _JSONError("Expected string key in object")
            key = self.parse_string()
            self.skip_whitespace()
            if self.i >= len(self.text) or self.text[self.i] != ':':
                raise _JSONError("Expected ':' after key")
            self.i += 1  # consume ':'
            self.skip_whitespace()
            obj[key] = self.parse_value()
            self.skip_whitespace()
            if self.i >= len(self.text):
                raise _JSONError("Unterminated object")
            if self.text[self.i] == ',':
                self.i += 1
                self.skip_whitespace()
                if self.i >= len(self.text) or self.text[self.i] == '}':
                    raise _JSONError("Trailing comma")
                continue
            elif self.text[self.i] == '}':
                self.i += 1
                self.skip_whitespace()
                return obj
            else:
                raise _JSONError("Expected ',' or '}' after value")

    def parse_array(self):
        self.i += 1  # consume '['
        self.skip_whitespace()
        arr = []
        while True:
            if self.i >= len(self.text):
                raise _JSONError("Unterminated array")
            c = self.text[self.i]
            if c == ']':
                self.i += 1
                self.skip_whitespace()
                return arr
            val = self.parse_value()
            arr.append(val)
            self.skip_whitespace()
            if self.i >= len(self.text):
                raise _JSONError("Unterminated array")
            if self.text[self.i] == ',':
                self.i += 1
                self.skip_whitespace()
                if self.i >= len(self.text) or self.text[self.i] == ']':
                    raise _JSONError("Trailing comma")
                continue
            elif self.text[self.i] == ']':
                self.i += 1
                self.skip_whitespace()
                return arr
            else:
                raise _JSONError("Expected ',' or ']' after value")

    def parse_number(self):
        start = self.i
        if self.i < len(self.text) and self.text[self.i] == '-':
            self.i += 1
        if self.i >= len(self.text) or not ('0' <= self.text[self.i] <= '9'):
            raise _JSONError("Invalid number")
        while self.i < len(self.text) and (self.text[self.i] in '0123456789.eE'):
            self.i += 1
        token = self.text[start:self.i]
        if token.startswith('-'):
            num_part = token[1:]
        else:
            num_part = token
        if num_part.startswith('0') and len(num_part) > 1 and num_part[1] not in '.eE':
            raise _JSONError("Leading zero in number")
        try:
            if '.' in token or 'e' in token or 'E' in token:
                return float(token)
            else:
                return int(token)
        except ValueError:
            raise _JSONError("Invalid number: " + token)

    def parse_string(self):
        self.i += 1  # consume opening '"'
        result = []
        while self.i < len(self.text):
            c = self.text[self.i]
            if c == '"':
                self.i += 1
                return ''.join(result)
            elif c == '\\':
                self.i += 1  # consume backslash
                if self.i >= len(self.text):
                    raise _JSONError("Unterminated string or invalid escape")
                e = self.text[self.i]
                if e == '"':
                    result.append('"')
                    self.i += 1
                elif e == '\\':
                    result.append('\\')
                    self.i += 1
                elif e == '/':
                    result.append('/')
                    self.i += 1
                elif e == 'b':
                    result.append('\b')
                    self.i += 1
                elif e == 'f':
                    result.append('\f')
                    self.i += 1
                elif e == 'n':
                    result.append('\n')
                    self.i += 1
                elif e == 'r':
                    result.append('\r')
                    self.i += 1
                elif e == 't':
                    result.append('\t')
                    self.i += 1
                elif e == 'u':
                    if self.i + 5 > len(self.text):
                        raise _JSONError("Invalid unicode escape")
                    self.i += 1  # skip 'u'
                    hex_str = self.text[self.i:self.i + 4]
                    try:
                        code_point = int(hex_str, 16)
                    except ValueError:
                        raise _JSONError("Invalid unicode escape")
                    self.i += 4
                    result.append(chr(code_point))
                else:
                    raise _JSONError("Invalid escape: \\" + e)
            else:
                result.append(c)
                self.i += 1
        raise _JSONError("Unterminated string")

def parse(text: str):
    try:
        parser = _Parser(text)
        parser.skip_whitespace()
        if parser.i >= len(text):
            return None
        result = parser.parse_value()
        parser.skip_whitespace()
        if parser.i < len(text):
            return None
        return result
    except _JSONError:
        return None
