class _Parser:
    def __init__(self, text):
        self.text = text
        self.n = len(text)
        self.i = 0

    def skip_ws(self):
        while self.i < self.n and self.text[self.i] in ' \t\n\r':
            self.i += 1

    def parse(self):
        self.skip_ws()
        val = self.value()
        self.skip_ws()
        if self.i != self.n:
            raise ValueError("trailing data")
        return val

    def value(self):
        if self.i >= self.n:
            raise ValueError
        c = self.text[self.i]
        if c == '{':
            return self.object()
        if c == '[':
            return self.array()
        if c == '"':
            return self.string()
        if c == 't':
            return self.literal('true', True)
        if c == 'f':
            return self.literal('false', False)
        if c == 'n':
            return self.literal('null', None)
        if c == '-' or c.isdigit():
            return self.number()
        raise ValueError

    def literal(self, word, val):
        if self.text.startswith(word, self.i):
            self.i += len(word)
            return val
        raise ValueError

    def object(self):
        self.i += 1  # skip '{'
        self.skip_ws()
        obj = {}
        if self.i < self.n and self.text[self.i] == '}':
            self.i += 1
            return obj
        while True:
            if self.i >= self.n or self.text[self.i] != '"':
                raise ValueError
            key = self.string()
            self.skip_ws()
            if self.i >= self.n or self.text[self.i] != ':':
                raise ValueError
            self.i += 1
            self.skip_ws()
            val = self.value()
            obj[key] = val
            self.skip_ws()
            if self.i >= self.n:
                raise ValueError
            c = self.text[self.i]
            if c == ',':
                self.i += 1
                self.skip_ws()
                continue
            if c == '}':
                self.i += 1
                return obj
            raise ValueError

    def array(self):
        self.i += 1  # skip '['
        self.skip_ws()
        arr = []
        if self.i < self.n and self.text[self.i] == ']':
            self.i += 1
            return arr
        while True:
            val = self.value()
            arr.append(val)
            self.skip_ws()
            if self.i >= self.n:
                raise ValueError
            c = self.text[self.i]
            if c == ',':
                self.i += 1
                self.skip_ws()
                continue
            if c == ']':
                self.i += 1
                return arr
            raise ValueError

    def string(self):
        self.i += 1  # skip opening quote
        chars = []
        while True:
            if self.i >= self.n:
                raise ValueError
            c = self.text[self.i]
            if c == '"':
                self.i += 1
                return ''.join(chars)
            if c == '\\':
                self.i += 1
                if self.i >= self.n:
                    raise ValueError
                e = self.text[self.i]
                if e == 'u':
                    hex_start = self.i + 1
                    if hex_start + 4 > self.n:
                        raise ValueError
                    hex_str = self.text[hex_start:hex_start + 4]
                    for ch in hex_str:
                        if ch not in '0123456789abcdefABCDEF':
                            raise ValueError
                    code = int(hex_str, 16)
                    self.i = hex_start + 4
                    if 0xD800 <= code <= 0xDBFF:
                        if self.i + 1 < self.n and self.text[self.i] == '\\' and self.text[self.i + 1] == 'u':
                            hex_start2 = self.i + 2
                            if hex_start2 + 4 > self.n:
                                raise ValueError
                            hex_str2 = self.text[hex_start2:hex_start2 + 4]
                            for ch in hex_str2:
                                if ch not in '0123456789abcdefABCDEF':
                                    raise ValueError
                            code2 = int(hex_str2, 16)
                            if 0xDC00 <= code2 <= 0xDFFF:
                                combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                chars.append(chr(combined))
                                self.i = hex_start2 + 4
                                continue
                            else:
                                raise ValueError
                        else:
                            raise ValueError
                    elif 0xDC00 <= code <= 0xDFFF:
                        pass  # lone low surrogate, allow
                    chars.append(chr(code))
                else:
                    mapping = {'"': '"', '\\': '\\', '/': '/', 'b': '\b', 'f': '\f', 'n': '\n', 'r': '\r', 't': '\t'}
                    if e not in mapping:
                        raise ValueError
                    chars.append(mapping[e])
                    self.i += 1
            else:
                if ord(c) < 0x20:
                    raise ValueError
                chars.append(c)
                self.i += 1

    def number(self):
        start = self.i
        if self.i < self.n and self.text[self.i] == '-':
            self.i += 1
        if self.i >= self.n:
            raise ValueError
        c = self.text[self.i]
        if c == '0':
            self.i += 1
            if self.i < self.n and self.text[self.i].isdigit():
                raise ValueError
        elif c in '123456789':
            while self.i < self.n and self.text[self.i].isdigit():
                self.i += 1
        else:
            raise ValueError
        is_float = False
        if self.i < self.n and self.text[self.i] == '.':
            is_float = True
            self.i += 1
            if self.i >= self.n or not self.text[self.i].isdigit():
                raise ValueError
            while self.i < self.n and self.text[self.i].isdigit():
                self.i += 1
        if self.i < self.n and self.text[self.i] in 'eE':
            is_float = True
            self.i += 1
            if self.i < self.n and self.text[self.i] in '+-':
                self.i += 1
            if self.i >= self.n or not self.text[self.i].isdigit():
                raise ValueError
            while self.i < self.n and self.text[self.i].isdigit():
                self.i += 1
        s = self.text[start:self.i]
        if is_float:
            return float(s)
        return int(s)


def parse(text):
    try:
        return _Parser(text).parse()
    except Exception:
        return None
