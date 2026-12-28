import sys


class JSONParser:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0

    def skip_whitespace(self):
        while self.pos < len(self.text) and self.text[self.pos] in ' \t\n\r':
            self.pos += 1

    def parse(self):
        self.skip_whitespace()
        if self.pos >= len(self.text):
            return None
        result = self.parse_value()
        self.skip_whitespace()
        if self.pos < len(self.text):
            return None  # trailing garbage
        return result

    def parse_value(self):
        self.skip_whitespace()
        if self.pos >= len(self.text):
            return None
        ch = self.text[self.pos]
        if ch == '{':
            return self.parse_object()
        elif ch == '[':
            return self.parse_array()
        elif ch == '"':
            return self.parse_string()
        elif ch == 't':
            return self.parse_true()
        elif ch == 'f':
            return self.parse_false()
        elif ch == 'n':
            return self.parse_null()
        elif ch == '-' or ch.isdigit():
            return self.parse_number()
        else:
            return None

    def parse_object(self):
        if self.pos >= len(self.text) or self.text[self.pos] != '{':
            return None
        self.pos += 1
        self.skip_whitespace()
        # first key-value pair
        key = self.parse_string()
        if key is None:
            return None
        self.skip_whitespace()
        if self.pos >= len(self.text) or self.text[self.pos] != ':':
            return None
        self.pos += 1
        self.skip_whitespace()
        value = self.parse_value()
        if value is None:
            return None
        self.skip_whitespace()
        while self.pos < len(self.text) and self.text[self.pos] == ',':
            self.pos += 1
            self.skip_whitespace()
            key = self.parse_string()
            if key is None:
                return None
            self.skip_whitespace()
            if self.pos >= len(self.text) or self.text[self.pos] != ':':
                return None
            self.pos += 1
            self.skip_whitespace()
            value = self.parse_value()
            if value is None:
                return None
            self.skip_whitespace()
        if self.pos >= len(self.text) or self.text[self.pos] != '}':
            return None
        self.pos += 1
        return {}

    def parse_array(self):
        if self.pos >= len(self.text) or self.text[self.pos] != '[':
            return None
        self.pos += 1
        self.skip_whitespace()
        # first element (may be none if empty)
        if self.pos < len(self.text) and self.text[self.pos] == ']':
            self.pos += 1
            return []
        elements = []
        while True:
            self.skip_whitespace()
            val = self.parse_value()
            if val is None:
                return None
            elements.append(val)
            self.skip_whitespace()
            if self.pos >= len(self.text):
                return None
            if self.text[self.pos] == ',':
                self.pos += 1
                continue
            elif self.text[self.pos] == ']':
                self.pos += 1
                break
            else:
                return None
        return elements

    def parse_string(self):
        if self.pos >= len(self.text) or self.text[self.pos] != '"':
            return None
        self.pos += 1
        chars = []
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            if ch == '"':
                self.pos += 1
                return ''.join(chars)
            elif ch == '\\':
                self.pos += 1
                if self.pos >= len(self.text):
                    return None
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
                    # unicode escape \uXXXX
                    if self.pos + 4 >= len(self.text):
                        return None
                    hex_str = self.text[self.pos+1:self.pos+5]
                    try:
                        code_point = int(hex_str, 16)
                    except ValueError:
                        return None
                    chars.append(chr(code_point))
                    self.pos += 4  # will add 1 below
                else:
                    return None  # invalid escape
                self.pos += 1
            else:
                chars.append(ch)
                self.pos += 1
        return None  # unterminated string

    def parse_number(self):
        start = self.pos
        # optional minus
        if self.pos < len(self.text) and self.text[self.pos] == '-':
            self.pos += 1
        # integer part
        if self.pos >= len(self.text):
            return None
        if not self.text[self.pos].isdigit():
            return None
        # check for leading zero
        if self.text[self.pos] == '0':
            self.pos += 1
            if self.pos < len(self.text) and self.text[self.pos].isdigit():
                return None  # leading zero like 007
        while self.pos < len(self.text) and self.text[self.pos].isdigit():
            self.pos += 1
        # fractional part
        is_float = False
        if self.pos < len(self.text) and self.text[self.pos] == '.':
            is_float = True
            self.pos += 1
            if self.pos >= len(self.text) or not self.text[self.pos].isdigit():
                return None  # need at least one digit after dot
            while self.pos < len(self.text) and self.text[self.pos].isdigit():
                self.pos += 1
        # exponent part
        if self.pos < len(self.text) and self.text[self.pos] in 'eE':
            is_float = True
            self.pos += 1
            if self.pos < len(self.text) and self.text[self.pos] in '+-':
                self.pos += 1
            if self.pos >= len(self.text) or not self.text[self.pos].isdigit():
                return None  # need at least one digit in exponent
            while self.pos < len(self.text) and self.text[self.pos].isdigit():
                self.pos += 1
        # slice the number string
        num_str = self.text[start:self.pos]
        # determine int or float
        if is_float:
            try:
                return float(num_str)
            except ValueError:
                return None
        else:
            try:
                return int(num_str)
            except ValueError:
                return None

    def parse_true(self):
        if self.text[self.pos:self.pos+4] == 'true':
            self.pos += 4
            return True
        return None

    def parse_false(self):
        if self.text[self.pos:self.pos+5] == 'false':
            self.pos += 5
            return False
        return None

    def parse_null(self):
        if self.text[self.pos:self.pos+4] == 'null':
            self.pos += 4
            return None
        return None


def parse(text: str):
    parser = JSONParser(text)
    return parser.parse()
