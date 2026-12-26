class _ParseError(Exception):
    pass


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


class _Parser:
    __slots__ = ("s", "n", "i")

    def __init__(self, text):
        self.s = text
        self.n = len(text)
        self.i = 0

    def parse(self):
        self.skip_ws()
        value = self.value()
        self.skip_ws()
        if self.i != self.n:
            raise _ParseError
        return value

    def skip_ws(self):
        s = self.s
        n = self.n
        i = self.i
        while i < n and s[i] in " \t\r\n":
            i += 1
        self.i = i

    def value(self):
        if self.i >= self.n:
            raise _ParseError

        c = self.s[self.i]

        if c == '{':
            return self.object()
        if c == '[':
            return self.array()
        if c == '"':
            return self.string()
        if c == '-' or ('0' <= c <= '9'):
            return self.number()
        if c == 't':
            return self.literal('true', True)
        if c == 'f':
            return self.literal('false', False)
        if c == 'n':
            return self.literal('null', None)

        raise _ParseError

    def literal(self, word, result):
        if self.s.startswith(word, self.i):
            self.i += len(word)
            return result
        raise _ParseError

    def number(self):
        s = self.s
        n = self.n
        i = self.i
        start = i

        if s[i] == '-':
            i += 1
            if i >= n:
                raise _ParseError

        if not ('0' <= s[i] <= '9'):
            raise _ParseError

        if s[i] == '0':
            i += 1
            if i < n and ('0' <= s[i] <= '9'):
                raise _ParseError
        else:
            i += 1
            while i < n and ('0' <= s[i] <= '9'):
                i += 1

        is_float = False

        if i < n and s[i] == '.':
            is_float = True
            i += 1
            if i >= n or not ('0' <= s[i] <= '9'):
                raise _ParseError
            while i < n and ('0' <= s[i] <= '9'):
                i += 1

        if i < n and (s[i] == 'e' or s[i] == 'E'):
            is_float = True
            i += 1
            if i < n and (s[i] == '+' or s[i] == '-'):
                i += 1
            if i >= n or not ('0' <= s[i] <= '9'):
                raise _ParseError
            while i < n and ('0' <= s[i] <= '9'):
                i += 1

        self.i = i
        token = s[start:i]

        if is_float:
            return float(token)
        return int(token)

    def _hex4(self, pos):
        s = self.s
        if pos + 4 > self.n:
            raise _ParseError

        value = 0
        for k in range(pos, pos + 4):
            c = s[k]
            if '0' <= c <= '9':
                digit = ord(c) - ord('0')
            elif 'a' <= c <= 'f':
                digit = ord(c) - ord('a') + 10
            elif 'A' <= c <= 'F':
                digit = ord(c) - ord('A') + 10
            else:
                raise _ParseError
            value = (value << 4) | digit

        return value

    def string(self):
        s = self.s
        n = self.n
        i = self.i

        # Assume s[i] is '"'
        i += 1
        out = []

        while i < n:
            c = s[i]

            if c == '"':
                self.i = i + 1
                return ''.join(out)

            if c == '\\':
                i += 1
                if i >= n:
                    raise _ParseError

                esc = s[i]
                i += 1

                if esc == 'u':
                    cp = self._hex4(i)
                    i += 4

                    if 0xD800 <= cp <= 0xDBFF:
                        if (
                            i + 6 <= n
                            and s[i] == '\\'
                            and s[i + 1] == 'u'
                        ):
                            low = self._hex4(i + 2)
                            if 0xDC00 <= low <= 0xDFFF:
                                cp = (
                                    0x10000
                                    + ((cp - 0xD800) << 10)
                                    + (low - 0xDC00)
                                )
                                i += 6

                    out.append(chr(cp))
                else:
                    mapped = _ESCAPES.get(esc)
                    if mapped is None:
                        raise _ParseError
                    out.append(mapped)
            else:
                if ord(c) < 0x20:
                    raise _ParseError
                out.append(c)
                i += 1

        self.i = i
        raise _ParseError

    def array(self):
        self.i += 1
        self.skip_ws()

        result = []

        if self.i < self.n and self.s[self.i] == ']':
            self.i += 1
            return result

        while True:
            self.skip_ws()
            result.append(self.value())
            self.skip_ws()

            if self.i >= self.n:
                raise _ParseError

            c = self.s[self.i]

            if c == ',':
                self.i += 1
                continue

            if c == ']':
                self.i += 1
                return result

            raise _ParseError

    def object(self):
        self.i += 1
        self.skip_ws()

        result = {}

        if self.i < self.n and self.s[self.i] == '}':
            self.i += 1
            return result

        while True:
            self.skip_ws()

            if self.i >= self.n or self.s[self.i] != '"':
                raise _ParseError

            key = self.string()

            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ':':
                raise _ParseError

            self.i += 1
            self.skip_ws()

            result[key] = self.value()

            self.skip_ws()
            if self.i >= self.n:
                raise _ParseError

            c = self.s[self.i]

            if c == ',':
                self.i += 1
                continue

            if c == '}':
                self.i += 1
                return result

            raise _ParseError


def parse(text: str):
    if not isinstance(text, str):
        return None

    try:
        return _Parser(text).parse()
    except (_ParseError, ValueError, OverflowError, RecursionError):
        return None
