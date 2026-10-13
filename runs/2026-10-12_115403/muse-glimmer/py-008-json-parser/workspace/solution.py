def parse(text: str):
    class Parser:
        def __init__(self, s):
            self.s = s
            self.n = len(s)
            self.i = 0

        def skip_ws(self):
            while self.i < self.n and self.s[self.i] in ' \t\r\n':
                self.i += 1

        def parse(self):
            self.skip_ws()
            val = self.parse_value()
            self.skip_ws()
            if self.i != self.n:
                raise ValueError
            return val

        def parse_value(self):
            self.skip_ws()
            if self.i >= self.n:
                raise ValueError
            c = self.s[self.i]
            if c == '{':
                return self.parse_object()
            if c == '[':
                return self.parse_array()
            if c == '"':
                return self.parse_string()
            if c == '-' or c.isdigit():
                return self.parse_number()
            if self.s.startswith('true', self.i):
                self.i += 4
                return True
            if self.s.startswith('false', self.i):
                self.i += 5
                return False
            if self.s.startswith('null', self.i):
                self.i += 4
                return None
            raise ValueError

        def parse_object(self):
            if self.s[self.i] != '{':
                raise ValueError
            self.i += 1
            self.skip_ws()
            obj = {}
            if self.i < self.n and self.s[self.i] == '}':
                self.i += 1
                return obj
            while True:
                self.skip_ws()
                if self.i >= self.n or self.s[self.i] != '"':
                    raise ValueError
                key = self.parse_string()
                self.skip_ws()
                if self.i >= self.n or self.s[self.i] != ':':
                    raise ValueError
                self.i += 1
                self.skip_ws()
                value = self.parse_value()
                obj[key] = value
                self.skip_ws()
                if self.i >= self.n:
                    raise ValueError
                if self.s[self.i] == '}':
                    self.i += 1
                    return obj
                if self.s[self.i] != ',':
                    raise ValueError
                self.i += 1

        def parse_array(self):
            if self.s[self.i] != '[':
                raise ValueError
            self.i += 1
            self.skip_ws()
            arr = []
            if self.i < self.n and self.s[self.i] == ']':
                self.i += 1
                return arr
            while True:
                self.skip_ws()
                value = self.parse_value()
                arr.append(value)
                self.skip_ws()
                if self.i >= self.n:
                    raise ValueError
                if self.s[self.i] == ']':
                    self.i += 1
                    return arr
                if self.s[self.i] != ',':
                    raise ValueError
                self.i += 1

        def parse_string(self):
            if self.s[self.i] != '"':
                raise ValueError
            i = self.i + 1
            n = self.n
            s = self.s
            out = []
            while i < n:
                c = s[i]
                if c == '"':
                    i += 1
                    self.i = i
                    return ''.join(out)
                if c == '\\':
                    i += 1
                    if i >= n:
                        raise ValueError
                    esc = s[i]
                    if esc == '"':
                        out.append('"')
                        i += 1
                    elif esc == '\\':
                        out.append('\\')
                        i += 1
                    elif esc == '/':
                        out.append('/')
                        i += 1
                    elif esc == 'b':
                        out.append('\b')
                        i += 1
                    elif esc == 'f':
                        out.append('\f')
                        i += 1
                    elif esc == 'n':
                        out.append('\n')
                        i += 1
                    elif esc == 'r':
                        out.append('\r')
                        i += 1
                    elif esc == 't':
                        out.append('\t')
                        i += 1
                    elif esc == 'u':
                        if i + 4 >= n:
                            raise ValueError
                        hex_seq = s[i+1:i+5]
                        if len(hex_seq) != 4 or any(ch not in '0123456789abcdefABCDEF' for ch in hex_seq):
                            raise ValueError
                        code = int(hex_seq, 16)
                        out.append(chr(code))
                        i += 5
                    else:
                        raise ValueError
                    continue
                if ord(c) < 32:
                    raise ValueError
                out.append(c)
                i += 1
            raise ValueError

        def parse_number(self):
            i = self.i
            n = self.n
            s = self.s
            start = i
            if i < n and s[i] == '-':
                i += 1
            if i >= n or not s[i].isdigit():
                raise ValueError
            first = s[i]
            if first == '0':
                i += 1
                if i < n and s[i].isdigit():
                    raise ValueError
            else:
                i += 1
                while i < n and s[i].isdigit():
                    i += 1
            if i < n and s[i] == '.':
                i += 1
                if i >= n or not s[i].isdigit():
                    raise ValueError
                i += 1
                while i < n and s[i].isdigit():
                    i += 1
            if i < n and s[i] in 'eE':
                i += 1
                if i < n and s[i] in '+-':
                    i += 1
                if i >= n or not s[i].isdigit():
                    raise ValueError
                i += 1
                while i < n and s[i].isdigit():
                    i += 1
            num_str = s[start:i]
            self.i = i
            if '.' in num_str or 'e' in num_str or 'E' in num_str:
                return float(num_str)
            return int(num_str)

    try:
        parser = Parser(text)
        return parser.parse()
    except Exception:
        return None
