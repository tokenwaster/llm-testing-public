def parse(text: str):
    class _Error(Exception):
        pass

    class _P:
        HEX = frozenset('0123456789abcdefABCDEF')
        _ESCAPES = {
            '"': '"',
            '\\': '\\',
            '/': '/',
            'b': '\b',
            'f': '\f',
            'n': '\n',
            'r': '\r',
            't': '\t',
        }

        def __init__(self, text):
            self.text = text
            self.pos = 0
            self.n = len(text)

        def skip_ws(self):
            t = self.text
            p = self.pos
            n = self.n
            while p < n and t[p] in ' \t\n\r':
                p += 1
            self.pos = p

        def parse_value(self):
            self.skip_ws()
            if self.pos >= self.n:
                raise _Error
            c = self.text[self.pos]
            if c == '{':
                return self.parse_object()
            if c == '[':
                return self.parse_array()
            if c == '"':
                return self.parse_string()
            if c == '-' or '0' <= c <= '9':
                return self.parse_number()
            if c == 't':
                return self._lit('true', True)
            if c == 'f':
                return self._lit('false', False)
            if c == 'n':
                return self._lit('null', None)
            raise _Error

        def _lit(self, word, val):
            end = self.pos + len(word)
            if self.text[self.pos:end] == word:
                self.pos = end
                return val
            raise _Error

        def parse_number(self):
            t = self.text
            n = self.n
            start = self.pos
            if t[self.pos] == '-':
                self.pos += 1
            if self.pos >= n:
                raise _Error
            c = t[self.pos]
            if c == '0':
                self.pos += 1
            elif '1' <= c <= '9':
                self.pos += 1
                while self.pos < n and '0' <= t[self.pos] <= '9':
                    self.pos += 1
            else:
                raise _Error

            is_float = False
            if self.pos < n and t[self.pos] == '.':
                self.pos += 1
                if self.pos >= n or not ('0' <= t[self.pos] <= '9'):
                    raise _Error
                is_float = True
                while self.pos < n and '0' <= t[self.pos] <= '9':
                    self.pos += 1

            if self.pos < n and t[self.pos] in 'eE':
                self.pos += 1
                if self.pos < n and t[self.pos] in '+-':
                    self.pos += 1
                if self.pos >= n or not ('0' <= t[self.pos] <= '9'):
                    raise _Error
                is_float = True
                while self.pos < n and '0' <= t[self.pos] <= '9':
                    self.pos += 1

            num_str = t[start:self.pos]
            try:
                return float(num_str) if is_float else int(num_str)
            except ValueError:
                raise _Error

        def parse_string(self):
            self.pos += 1  # opening quote
            t = self.text
            n = self.n
            chars = []
            while self.pos < n:
                c = t[self.pos]
                if c == '"':
                    self.pos += 1
                    return ''.join(chars)
                if c == '\\':
                    self.pos += 1
                    if self.pos >= n:
                        raise _Error
                    e = t[self.pos]
                    if e == 'u':
                        self.pos += 1  # past 'u'
                        if self.pos + 4 > n:
                            raise _Error
                        hs = t[self.pos:self.pos + 4]
                        if not all(ch in self.HEX for ch in hs):
                            raise _Error
                        code = int(hs, 16)
                        self.pos += 4
                        if 0xD800 <= code <= 0xDBFF:
                            if (self.pos < n and t[self.pos] == '\\'
                                    and self.pos + 1 < n and t[self.pos + 1] == 'u'):
                                self.pos += 2
                                if self.pos + 4 > n:
                                    raise _Error
                                hs2 = t[self.pos:self.pos + 4]
                                if not all(ch in self.HEX for ch in hs2):
                                    raise _Error
                                code2 = int(hs2, 16)
                                self.pos += 4
                                if 0xDC00 <= code2 <= 0xDFFF:
                                    chars.append(chr(0x10000 +
                                                      ((code - 0xD800) << 10) +
                                                      (code2 - 0xDC00)))
                                else:
                                    chars.append(chr(code))
                            else:
                                chars.append(chr(code))
                        elif 0xDC00 <= code <= 0xDFFF:
                            chars.append(chr(code))
                        else:
                            chars.append(chr(code))
                    else:
                        if e not in self._ESCAPES:
                            raise _Error
                        chars.append(self._ESCAPES[e])
                        self.pos += 1
                    continue
                if ord(c) < 0x20:
                    raise _Error
                chars.append(c)
                self.pos += 1
            raise _Error  # unterminated string

        def parse_object(self):
            self.pos += 1  # '{'
            self.skip_ws()
            obj = {}
            if self.pos < self.n and self.text[self.pos] == '}':
                self.pos += 1
                return obj
            while True:
                self.skip_ws()
                if self.pos >= self.n or self.text[self.pos] != '"':
                    raise _Error
                key = self.parse_string()
                self.skip_ws()
                if self.pos >= self.n or self.text[self.pos] != ':':
                    raise _Error
                self.pos += 1
                self.skip_ws()
                obj[key] = self.parse_value()
                self.skip_ws()
                if self.pos >= self.n:
                    raise _Error
                c = self.text[self.pos]
                if c == ',':
                    self.pos += 1
                    self.skip_ws()
                    if self.pos < self.n and self.text[self.pos] == '}':
                        raise _Error  # trailing comma
                elif c == '}':
                    self.pos += 1
                    return obj
                else:
                    raise _Error

        def parse_array(self):
            self.pos += 1  # '['
            self.skip_ws()
            arr = []
            if self.pos < self.n and self.text[self.pos] == ']':
                self.pos += 1
                return arr
            while True:
                self.skip_ws()
                arr.append(self.parse_value())
                self.skip_ws()
                if self.pos >= self.n:
                    raise _Error
                c = self.text[self.pos]
                if c == ',':
                    self.pos += 1
                    self.skip_ws()
                    if self.pos < self.n and self.text[self.pos] == ']':
                        raise _Error  # trailing comma
                elif c == ']':
                    self.pos += 1
                    return arr
                else:
                    raise _Error

    try:
        p = _P(text)
        result = p.parse_value()
        p.skip_ws()
        if p.pos != p.n:
            raise _Error
        return result
    except _Error:
        return None
