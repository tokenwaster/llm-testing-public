def parse(text: str):
    try:
        if not isinstance(text, str):
            return None
        p = _Parser(text)
        p.ws()
        v = p.value()
        p.ws()
        if p.i != len(p.s):
            return None
        return v
    except (ValueError, IndexError, RecursionError):
        return None


class _Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0

    def ws(self):
        s = self.s
        n = len(s)
        while self.i < n and s[self.i] in " \t\n\r":
            self.i += 1

    def value(self):
        s = self.s
        if self.i >= len(s):
            raise ValueError
        c = s[self.i]
        if c == "{":
            return self.obj()
        if c == "[":
            return self.arr()
        if c == '"':
            return self.string()
        if s.startswith("true", self.i):
            self.i += 4
            return True
        if s.startswith("false", self.i):
            self.i += 5
            return False
        if s.startswith("null", self.i):
            self.i += 4
            return None
        return self.number()

    def obj(self):
        self.i += 1
        res = {}
        self.ws()
        if self.s[self.i] == "}":
            self.i += 1
            return res
        while True:
            self.ws()
            if self.s[self.i] != '"':
                raise ValueError
            k = self.string()
            self.ws()
            if self.s[self.i] != ":":
                raise ValueError
            self.i += 1
            self.ws()
            res[k] = self.value()
            self.ws()
            c = self.s[self.i]
            self.i += 1
            if c == ",":
                continue
            if c == "}":
                return res
            raise ValueError

    def arr(self):
        self.i += 1
        res = []
        self.ws()
        if self.s[self.i] == "]":
            self.i += 1
            return res
        while True:
            self.ws()
            res.append(self.value())
            self.ws()
            c = self.s[self.i]
            self.i += 1
            if c == ",":
                continue
            if c == "]":
                return res
            raise ValueError

    def string(self):
        s = self.s
        self.i += 1
        out = []
        esc = {'"': '"', "\\": "\\", "/": "/", "b": "\b",
               "f": "\f", "n": "\n", "r": "\r", "t": "\t"}
        while True:
            if self.i >= len(s):
                raise ValueError
            c = s[self.i]
            self.i += 1
            if c == '"':
                return "".join(out)
            if c == "\\":
                e = s[self.i]
                self.i += 1
                if e in esc:
                    out.append(esc[e])
                elif e == "u":
                    out.append(chr(self.hex4()))
                    cp = ord(out[-1])
                    if 0xD800 <= cp < 0xDC00 and s.startswith("\\u", self.i):
                        save = self.i
                        self.i += 2
                        lo = self.hex4()
                        if 0xDC00 <= lo < 0xE000:
                            out[-1] = chr(0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00))
                        else:
                            self.i = save
                else:
                    raise ValueError
            elif ord(c) < 0x20:
                raise ValueError
            else:
                out.append(c)

    def hex4(self):
        h = self.s[self.i:self.i + 4]
        if len(h) != 4 or any(ch not in "0123456789abcdefABCDEF" for ch in h):
            raise ValueError
        self.i += 4
        return int(h, 16)

    def number(self):
        s = self.s
        n = len(s)
        st = self.i
        i = st
        if i < n and s[i] == "-":
            i += 1
        if i >= n or not s[i].isascii() or not s[i].isdigit():
            raise ValueError
        if s[i] == "0":
            i += 1
        else:
            while i < n and s[i] in "0123456789":
                i += 1
        is_float = False
        if i < n and s[i] == ".":
            i += 1
            d = i
            while i < n and s[i] in "0123456789":
                i += 1
            if i == d:
                raise ValueError
            is_float = True
        if i < n and s[i] in "eE":
            i += 1
            if i < n and s[i] in "+-":
                i += 1
            d = i
            while i < n and s[i] in "0123456789":
                i += 1
            if i == d:
                raise ValueError
            is_float = True
        self.i = i
        t = s[st:i]
        return float(t) if is_float else int(t)
