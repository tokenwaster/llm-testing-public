def parse(text: str):
    class Parser:
        def __init__(self, text):
            self.text = text
            self.pos = 0
            self.error = False

        def skip_whitespace(self):
            while self.pos < len(self.text) and self.text[self.pos] in " \n\r\t":
                self.pos += 1

        def peek(self):
            return self.text[self.pos] if self.pos < len(self.text) else None

        def parse_value(self):
            self.skip_whitespace()
            char = self.peek()
            if char is None:
                return None
            if char == '{':
                return self.parse_object()
            if char == '[':
                return self.parse_array()
            if char == '"':
                return self.parse_string()
            if char == 't':
                if self.text.startswith("true", self.pos):
                    self.pos += 4
                    return True
                self.error = True
                return None
            if char == 'f':
                if self.text.startswith("false", self.pos):
                    self.pos += 5
                    return False
                self.error = True
                return None
            if char == 'n':
                if self.text.startswith("null", self.pos):
                    self.pos += 4
                    return None
                self.error = True
                return None
            if char.isdigit() or char == '-':
                return self.parse_number()
            self.error = True
            return None

        def parse_string(self):
            self.pos += 1  # skip "
            res = ""
            while self.pos < len(self.text) and self.text[self.pos] != '"':
                char = self.text[self.pos]
                if char == '\\':
                    self.pos += 1
                    if self.pos >= len(self.text):
                        self.error = True
                        return None
                    escape = self.text[self.pos]
                    if escape == '"':
                        res += '"'
                    elif escape == '\\':
                        res += '\\'
                    elif escape == '/':
                        res += '/'
                    elif escape == 'b':
                        res += '\b'
                    elif escape == 'f':
                        res += '\f'
                    elif escape == 'n':
                        res += '\n'
                    elif escape == 'r':
                        res += '\r'
                    elif escape == 't':
                        res += '\t'
                    elif escape == 'u':
                        u_str = self.text[self.pos + 1 : self.pos + 5]
                        if len(u_str) == 4 and all(c in "0123456789abcdefABCDEF" for c in u_str):
                            res += chr(int(u_str, 16))
                            self.pos += 4
                        else:
                            self.error = True
                            return None
                    else:
                        self.error = True
                        return None
                else:
                    res += char
                self.pos += 1
            
            if self.pos >= len(self.text) or self.text[self.pos] != '"':
                self.error = True
                return None
            self.pos += 1  # skip "
            return res

        def parse_number(self):
            start = self.pos
            sign = ""
            if self.pos < len(self.text) and self.text[self.pos] == '-':
                sign = "-"
                self.pos += 1
            
            integer_part = ""
            if self.pos < len(self.text) and self.text[self.pos].isdigit():
                if self.text[self.pos] == '0':
                    integer_part = '0'
                    self.pos += 1
                    if self.pos < len(self.text) and self.text[self.pos].isdigit():
                        self.error = True
                        return None
                else:
                    while self.pos < len(self.text) and self.text[self.pos].isdigit():
                        integer_part += self.text[self.pos]
                        self.pos += 1
            else:
                self.error = True
                return None

            fraction_part = ""
            if self.pos < len(self.text) and self.text[self.pos] == '.':
                self.pos += 1
                if self.pos >= len(self.text) or not self.text[self.pos].isdigit():
                    self.error = True
                    return None
                fraction_part = "."
                while self.pos < len(self.text) and self.text[self.pos].isdigit():
                    fraction_part += self.text[self.pos]
                    self.pos += 1
            
            exponent_part = ""
            if self.pos < len(self.text) and self.text[self.pos].lower() == 'e':
                self.pos += 1
                if self.pos < len(self.text) and self.text[self.pos] in "+-":
                    self.pos += 1
                if self.pos >= len(self.text) or not self.text[self.pos].isdigit():
                    self.error = True
                    return None
                exponent_part = "e"
                while self.pos < len(self.text) and self.text[self.pos].isdigit():
                    exponent_part += self.text[self.pos]
                    self.pos += 1
            
            res_str = sign + integer_part + fraction_part + exponent_part
            try:
                if fraction_part == "" and exponent_part == "":
                    return int(res_str)
                else:
                    return float(res_str)
            except ValueError:
                self.error = True
                return None

        def parse_object(self):
            self.pos += 1  # skip {
            obj = {}
            self.skip_whitespace()
            if self.peek() == '}':
                self.pos += 1
                return obj
            while True:
                self.skip_whitespace()
                key = self.parse_string()
                if key is None:
                    return None
                self.skip_whitespace()
                if self.peek() != ':':
                    self.error = True
                    return None
                self.pos += 1
                self.skip_whitespace()
                val = self.parse_value()
                if val is None:
                    return None
                obj[key] = val
                self.skip_whitespace()
                if self.peek() == '}':
                    self.pos += 1
                    break
                elif self.peek() == ',':
                    self.pos += 1
                else:
                    self.error = True
                    return None
            return obj

        def parse_array(self):
            self.pos += 1  # skip [
            arr = []
            self.skip_whitespace()
            if self.peek() == ']':
                self.pos += 1
                return arr
            while True:
                val = self.parse_value()
                if val is None:
                    return None
                arr.append(val)
                self.skip_whitespace()
                if self.peek() == ']':
                    self.pos += 1
                    break
                elif self.peek() == ',':
                    self.pos += 1
                else:
                    self.error = True
                    return None
            return arr

    p = Parser(text)
    result = p.parse_value()
    if p.error or result is None:
        return None
    p.skip_whitespace()
    if p.pos != len(p.text):
        return None
    return result
