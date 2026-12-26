"""A hand-written JSON parser (no `json` module used)."""

import sys


class _JSONError(Exception):
    """Raised internally when the input is not valid JSON."""


_WS = ' \t\n\r'
_DIGITS = '0123456789'
_HEX = '0123456789abcdefABCDEF'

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


def _is_hex(part):
    return len(part) == 4 and all(c in _HEX for c in part)


class _Parser:
    __slots__ = ('s', 'n', 'i')

    def __init__(self, s):
        self.s = s
        self.n = len(s)
        self.i = 0

    def error(self):
        raise _JSONError('invalid JSON')

    def skip_ws(self):
        s, n = self.s, self.n
        i = self.i
        while i < n and s[i] in _WS:
            i += 1
        self.i = i

    def parse_document(self):
        self.skip_ws()
        value = self.parse_value()
        self.skip_ws()
        if self.i != self.n:
            self.error()  # trailing garbage
        return value

    def parse_value(self):
        self.skip_ws()
        if self.i >= self.n:
            self.error()
        c = self.s[self.i]
        if c == '{':
            return self.parse_object()
        if c == '[':
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == '-' or '0' <= c <= '9':
            return self.parse_number()
        if c == 't':
            self.expect_literal('true')
            return True
        if c == 'f':
            self.expect_literal('false')
            return False
        if c == 'n':
            self.expect_literal('null')
            return None
        self.error()

    def expect_literal(self, lit):
        end = self.i + len(lit)
        if self.s[self.i:end] != lit:
            self.error()
        self.i = end

    def parse_number(self):
        s, n = self.s, self.n
        i = self.i
        start = i
        if s[i] == '-':
            i += 1
        if i >= n:
            self.error()
        c = s[i]
        if c == '0':
            i += 1  # leading zero: only '0' itself allowed
        elif '1' <= c <= '9':
            while i < n and s[i] in _DIGITS:
                i += 1
        else:
            self.error()
        is_float = False
        if i < n and s[i] == '.':
            is_float = True
            i += 1
            if i >= n or s[i] not in _DIGITS:
                self.error()
            while i < n and s[i] in _DIGITS:
                i += 1
        if i < n and (s[i] == 'e' or s[i] == 'E'):
            is_float = True
            i += 1
            if i < n and (s[i] == '+' or s[i] == '-'):
                i += 1
            if i >= n or s[i] not in _DIGITS:
                self.error()
            while i < n and s[i] in _DIGITS:
                i += 1
        self.i = i
        text = s[start:i]
        if is_float:
            return float(text)
        return int(text)

    def parse_string(self):
        s, n = self.s, self.n
        i = self.i + 1  # skip the opening quote
        parts = []
        while True:
            if i >= n:
                self.error()  # unterminated string
            c = s[i]
            if c == '"':
                i += 1
                break
            if c == '\\':
                i += 1
                if i >= n:
                    self.error()
                e = s[i]
                if e in _ESCAPES:
                    parts.append(_ESCAPES[e])
                    i += 1
                elif e == 'u':
                    if i + 5 > n:
                        self.error()
                    hex1 = s[i + 1:i + 5]
                    if not _is_hex(hex1):
                        self.error()
                    code = int(hex1, 16)
                    i += 5
                    # Combine a UTF-16 surrogate pair if present.
                    if (0xD800 <= code <= 0xDBFF and i + 6 <= n
                            and s[i] == '\\' and s[i + 1] == 'u'):
                        hex2 = s[i + 2:i + 6]
                        if _is_hex(hex2):
                            low = int(hex2, 16)
                            if 0xDC00 <= low <= 0xDFFF:
                                code = (0x10000 + ((code - 0xD800) << 10)
                                        + (low - 0xDC00))
                                i += 6
                    parts.append(chr(code))
                else:
                    self.error()  # invalid escape sequence
            elif c < ' ':
                self.error()  # unescaped control character
            else:
                parts.append(c)
                i += 1
        self.i = i
        return ''.join(parts)

    def parse_object(self):
        self.i += 1  # skip '{'
        obj = {}
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == '}':
            self.i += 1
            return obj
        while True:
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != '"':
                self.error()  # keys must be strings; rejects trailing commas
            key = self.parse_string()
            self.skip_ws()
            if self.i >= self.n or self.s[self.i] != ':':
                self.error()
            self.i += 1
            obj[key] = self.parse_value()
            self.skip_ws()
            if self.i >= self.n:
                self.error()
            c = self.s[self.i]
            if c == ',':
                self.i += 1
                continue
            if c == '}':
                self.i += 1
                return obj
            self.error()

    def parse_array(self):
        self.i += 1  # skip '['
        arr = []
        self.skip_ws()
        if self.i < self.n and self.s[self.i] == ']':
            self.i += 1
            return arr
        while True:
            arr.append(self.parse_value())
            self.skip_ws()
            if self.i >= self.n:
                self.error()
            c = self.s[self.i]
            if c == ',':
                self.i += 1
                continue
            if c == ']':
                self.i += 1
                return arr
            self.error()


def parse(text: str):
    """Parse a JSON document and return the equivalent Python object.

    Returns the dict / list / str / int / float / bool / None value on
    success, or None if the input is not valid JSON.  (Note that valid
    JSON ``null`` also parses to None.)
    """
    if not isinstance(text, str):
        return None
    parser = _Parser(text)
    old_limit = sys.getrecursionlimit()
    try:
        sys.setrecursionlimit(max(old_limit, 10000))
        try:
            return parser.parse_document()
        except RecursionError:
            return None
    except _JSONError:
        return None
    finally:
        sys.setrecursionlimit(old_limit)
