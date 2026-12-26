_HEX = "0123456789abcdefABCDEF"


def _hexval(c):
    o = ord(c)
    if 48 <= o <= 57:
        return o - 48
    if 97 <= o <= 102:
        return o - 97 + 10
    if 65 <= o <= 70:
        return o - 65 + 10
    return -1


class _Err(Exception):
    pass


class _Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0
        self.n = len(s)

    def err(self):
        raise _Err()

    def skip_ws(self):
        s = self.s
        n = self.n
        i = self.i
        while i < n:
            c = s[i]
            if c == ' ' or c == '\t' or c == '\n' or c == '\r':
                i += 1
            else:
                break
        self.i = i

    # ---- value dispatch -------------------------------------------------
    def parse_value(self):
        self.skip_ws()
        if self.i >= self.n:
            self.err()
        c = self.s[self.i]
        if c == '{':
            return self.parse_object()
        if c == '[':
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == 't':
            return self.parse_word("true", True)
        if c == 'f':
            return self.parse_word("false", False)
        if c == 'n':
            return self.parse_word("null", None)
        if c == '-' or ('0' <= c <= '9'):
            return self.parse_number()
        self.err()

    def parse_word(self, word, val):
        if self.s[self.i:self.i + len(word)] != word:
            self.err()
        self.i += len(word)
        return val

    # ---- containers -----------------------------------------------------
    def parse_object(self):
        self.i += 1  # '{'
        obj = {}
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == '}':
            self.i += 1
            return obj
        while True:
            self.skip_ws()
            key = self.parse_string()
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ':':
                self.err()
            self.i += 1
            self.skip_ws()
            obj[key] = self.parse_value()
            self.skip_ws()
            if self.i >= self.n:
                self.err()
            c = self.s[self.i]
            if c == ',':
                self.i += 1
                continue
            if c == '}':
                self.i += 1
                return obj
            self.err()

    def parse_array(self):
        self.i += 1  # '['
        arr = []
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == ']':
            self.i += 1
            return arr
        while True:
            self.skip_ws()
            arr.append(self.parse_value())
            self.skip_ws()
            if self.i >= self.n:
                self.err()
            c = self.s[self.i]
            if c == ',':
                self.i += 1
                continue
            if c == ']':
                self.i += 1
                return arr
            self.err()

    # ---- strings ---------------------------------------------------------
    def _read_hex4(self):
        s = self.s
        n = self.n
        if self.i + 4 > n:
            return -1
        code = 0
        for k in range(4):
            v = _hexval(s[self.i + k])
            if v < 0:
                return -1
            code = (code << 4) | v
        self.i += 4
        return code

    def parse_string(self):
        s = self.s
        n = self.n
        if self.i >= n or s[self.i] != '"':
            self.err()
        self.i += 1
        out = []
        while True:
            if self.i >= n:
                self.err()
            c = s[self.i]
            if c == '"':
                self.i += 1
                return ''.join(out)
            if c == '\\':
                self.i += 1
                if self.i >= n:
                    self.err()
                e = s[self.i]
                self.i += 1
                if e == '"':
                    out.append('"')
                elif e == '\\':
                    out.append('\\')
                elif e == '/':
                    out.append('/')
                elif e == 'b':
                    out.append('\b')
                elif e == 'f':
                    out.append('\f')
                elif e == 'n':
                    out.append('\n')
                elif e == 'r':
                    out.append('\r')
                elif e == 't':
                    out.append('\t')
                elif e == 'u':
                    code = self._read_hex4()
                    if code < 0:
                        self.err()
                    if 0xD800 <= code <= 0xDBFF:
                        if (self.i + 1 < n and s[self.i] == '\\'
                                and s[self.i + 1] == 'u'):
                            save = self.i
                            self.i += 2
                            code2 = self._read_hex4()
                            if code2 >= 0 and 0xDC00 <= code2 <= 0xDFFF:
                                combined = (0x10000
                                            + ((code - 0xD800) << 10)
                                            + (code2 - 0xDC00))
                                out.append(chr(combined))
                            else:
                                self.i = save
                                out.append(chr(code))
                        else:
                            out.append(chr(code))
                    else:
                        out.append(chr(code))
                else:
                    self.err()
            elif ord(c) < 0x20:
                self.err()
            else:
                out.append(c)
                self.i += 1

    # ---- numbers ----------------------------------------------------------
    def parse_number(self):
        s = self.s
        n = self.n
        i = self.i
        start = i
        if s[i] == '-':
            i += 1
        if i >= n:
            self.err()
        c = s[i]
        if c == '0':
            i += 1
        elif '1' <= c <= '9':
            while i < n and '0' <= s[i] <= '9':
                i += 1
        else:
            self.err()
        isfloat = False
        if i < n and s[i] == '.':
            isfloat = True
            i += 1
            if i >= n or not ('0' <= s[i] <= '9'):
                self.err()
            while i < n and '0' <= s[i] <= '9':
                i += 1
        if i < n and (s[i] == 'e' or s[i] == 'E'):
            isfloat = True
            i += 1
            if i < n and (s[i] == '+' or s[i] == '-'):
                i += 1
            if i >= n or not ('0' <= s[i] <= '9'):
                self.err()
            while i < n and '0' <= s[i] <= '9':
                i += 1
        tok = s[start:i]
        self.i = i
        if isfloat:
            return float(tok)
        return int(tok)


def parse(text):
    if not isinstance(text, str):
        return None
    try:
        p = _Parser(text)
        val = p.parse_value()
        p.skip_ws()
        if p.i != p.n:
            return None
        return val
    except _Err:
        return None
