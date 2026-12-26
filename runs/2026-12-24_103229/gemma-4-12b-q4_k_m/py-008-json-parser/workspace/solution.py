import re

def parse(text: str):
    class Parser:
        def __init__(self, text):
            self.text = text
            self.pos = 0

        def skip_whitespace(self):
            while self.pos < len(self.text) and self.text[self.pos] in ' \n\r\t':
                self.pos += 1

        def peek(self):
            return self.text[self.pos] if self.pos < len(self.text) else None

        def parse_value(self):
            self.skip_whitespace()
            char = self.peek()
            if char is None:
                return None
            if char == '"':
                return self.parse_string()
            if char == '[':
                return self.parse_array()
            if char == '{':
                return self.parse_object()
            if char == '-' or char.isdigit():
                return self.parse_number()
            if char in 'tfn':
                return self.parse_literal()
            return None

        def parse_string(self):
            if self.peek() != '"':
                return None
            self.pos += 1
            res = []
            while True:
                char = self.peek()
                if char is None:
                    return None
                if char == '"':
                    self.pos += 1
                    break
                if char == '\\':
                    self.pos += 1
                    esc = self.peek()
                    if esc is None:
                        return None
                    if esc == '"':
                        res.append('"')
                        self.pos += 1
                    elif esc == '\\':
                        res.append('\\')
                        self.pos += 1
                    elif esc == '/':
                        res.append('/')
                        self.pos += 1
                    elif esc == 'b':
                        res.append('\b')
                        self.pos += 1
                    elif esc == 'f':
                        res.append('\f')
                        self.pos += 1
                    elif esc == 'n':
                        res.append('\n')
                        self.pos += 1
                    elif esc == 'r':
                        res.append('\r')
                        self.pos += 1
                    elif esc == 't':
                        res.append('\t')
                        self.pos += 1
                    elif esc == 'u':
                        self.pos += 1
                        h = self.text[self.pos:self.pos+4]
                        if len(h) == 4 and all(c in '0123456789abcdefABCDEF' for c in h):
                            res.append(chr(int(h, 16)))
                            self.pos += 4
                        else:
                            return None
                    else:
                        return None
                else:
                    res.append(char)
                    self.pos += 1
            return "".join(res)

        def parse_number(self):
            start = self.pos
            while self.pos < len(self.text) and self.text[self.pos] in "0123456789.eE+-":
                self.pos += 1
            chunk = self.text[start:self.pos]
            if not chunk:
                return None
            # A JSON number must follow a strict pattern.
            # The regex ensures no leading zeros (except for 0.), 
            # no multiple dots/exponents, and valid signs.
            pattern = re.compile(r'^-?(?:0|[1-9]\d*)(?:\.\d+)?([eE][+-]?\d+)?$')
            if not pattern.match(chunk):
                return None
            if '.' in chunk or 'e' in chunk.lower():
                return float(chunk)
            return int(chunk)

        def parse_array(self):
            self.pos += 1  # skip '['
            res = []
            self.skip_whitespace()
            if self.peek() == ']':
                self.pos += 1
                return res
            while True:
                val = self.parse_value()
                if val is None:
                    return None
                res.append(val)
                self.skip_whitespace()
                if self.peek() == ']':
                    self.pos += 1
                    break
                elif self.peek() == ',':
                    self.pos += 1
                    self.skip_whitespace()
                    if self.peek() == ']':
                        return None  # Trailing comma
                else:
                    return None
            return res

        def parse_object(self):
            self.pos += 1  # skip '{'
            res = {}
            self.skip_whitespace()
            if self.peek() == '}':
                self.pos += 1
                return res
            while True:
                key = self.parse_string()
                if key is None:
                    return None
                self.skip_whitespace()
                if self.peek() != ':':
                    return None
                self.pos += 1
                self.skip_whitespace()
                val = self.parse_value()
                if val is None:
                    return None
                res[key] = val
                self.skip_whitespace()
                if self.peek() == '}':
                    self.pos += 1
                    break
                elif self.peek() == ',':
                    self.pos += 1
                    self.skip_whitespace()
                    if self.peek() == '}':
                        return None  # Trailing comma
                else:
                    return None
            return res

        def parse_literal(self):
            s = ""
            while self.pos < len(self.text) and not self.text[self.pos].isspace() and self.text[self.pos] not in ',1234567890.{}[]:':
                s += self.text[self.pos]
                self.pos += 1
            if s == 'true':
                return True
            if s == 'false':
                return False
            if s == 'null':
                return None
            return None

        p = self
        result = p.parse_value()
        p.skip_whitespace()
        if result is not None and p.pos == len(text):
            return result
        return None
    
    # The actual execution starts here.
    p_obj = Parser(text)
    res = p_obj.parse_value()
    p_obj.skip_whitespace()
    if res is not None and p_obj.pos == len(text):
        return res
    return None
