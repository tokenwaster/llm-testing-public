"""A from-scratch JSON parser (does not use the json module)."""


class _JSONParseError(Exception):
    """Internal error raised for malformed JSON input."""


_HEXDIGITS = frozenset("0123456789abcdefABCDEF")

_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


class _Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.n = len(text)

    # -- entry point -----------------------------------------------------
    def parse_document(self):
        self.skip_ws()
        if self._peek(0) is None:
            raise _JSONParseError()  # empty document
        value = self.parse_value()
        self.skip_ws()
        if self._peek(0) is not None:
            raise _JSONParseError()  # trailing garbage after the document
        return value

    # -- helpers ---------------------------------------------------------
    def skip_ws(self):
        text, n = self.text, self.n
        while self.pos < n and text[self.pos] in " \t\n\r":
            self.pos += 1

    def _peek(self, offset):
        idx = self.pos + offset
        if 0 <= idx < self.n:
            return self.text[idx]
        return None

    # -- grammar ---------------------------------------------------------
    def parse_value(self):
        self.skip_ws()
        c = self._peek(0)
        if c is None:
            raise _JSONParseError()
        if c == "{":
            return self.parse_object()
        if c == "[":
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == "-" or "0" <= c <= "9":
            return self.parse_number()
        if c == "t":
            return self._match_literal("true", True)
        if c == "f":
            return self._match_literal("false", False)
        if c == "n":
            return self._match_literal("null", None)
        raise _JSONParseError()

    def parse_object(self):
        obj = {}
        self.pos += 1  # consume '{'
        self.skip_ws()
        if self._peek(0) == "}":
            self.pos += 1
            return obj
        while True:
            self.skip_ws()
            if self._peek(0) != '"':
                raise _JSONParseError()
            key = self.parse_string()
            self.skip_ws()
            if self._peek(0) != ":":
                raise _JSONParseError()
            self.pos += 1  # consume ':'
            obj[key] = self.parse_value()
            self.skip_ws()
            c = self._peek(0)
            if c == "}":
                self.pos += 1
                return obj
            if c == ",":
                self.pos += 1
                continue
            raise _JSONParseError()

    def parse_array(self):
        arr = []
        self.pos += 1  # consume '['
        self.skip_ws()
        if self._peek(0) == "]":
            self.pos += 1
            return arr
        while True:
            arr.append(self.parse_value())
            self.skip_ws()
            c = self._peek(0)
            if c == "]":
                self.pos += 1
                return arr
            if c == ",":
                self.pos += 1
                continue
            raise _JSONParseError()

    def parse_string(self):
        # current character is the opening quote
        self.pos += 1
        chars = []
        text, n = self.text, self.n
        while True:
            if self.pos >= n:
                raise _JSONParseError()  # unterminated string
            c = text[self.pos]
            if c == '"':
                self.pos += 1
                return "".join(chars)
            if c == "\\":
                self.pos += 1
                esc = self._peek(0)
                if esc is None:
                    raise _JSONParseError()
                if esc in _ESCAPES:
                    chars.append(_ESCAPES[esc])
                    self.pos += 1
                elif esc == "u":
                    hex_str = text[self.pos + 1:self.pos + 5]
                    if len(hex_str) != 4 or any(ch not in _HEXDIGITS for ch in hex_str):
                        raise _JSONParseError()
                    code = int(hex_str, 16)
                    after = self.pos + 5
                    if 0xD800 <= code <= 0xDBFF:
                        # possibly a surrogate pair encoding a supplementary char
                        nxt = after
                        pair_hex = text[nxt + 2:nxt + 6]
                        if (text[nxt:nxt + 2] == "\\u" and len(pair_hex) == 4
                                and all(ch in _HEXDIGITS for ch in pair_hex)):
                            code2 = int(pair_hex, 16)
                            if 0xDC00 <= code2 <= 0xDFFF:
                                combined = 0x10000 + ((code - 0xD800) << 10) + (code2 - 0xDC00)
                                chars.append(chr(combined))
                                self.pos = nxt + 6
                                continue
                    chars.append(chr(code))
                    self.pos = after
                else:
                    raise _JSONParseError()
            elif ord(c) < 0x20:
                # unescaped control characters are not allowed in strings
                raise _JSONParseError()
            else:
                chars.append(c)
                self.pos += 1

    def parse_number(self):
        start = self.pos
        text, n = self.text, self.n
        if text[self.pos] == "-":
            self.pos += 1
        # integer part (no leading zeros allowed beyond a single '0')
        if self.pos >= n or not ("0" <= text[self.pos] <= "9"):
            raise _JSONParseError()
        if text[self.pos] == "0":
            self.pos += 1
        else:
            while self.pos < n and "0" <= text[self.pos] <= "9":
                self.pos += 1
        is_float = False
        # fraction part
        if self._peek(0) == ".":
            is_float = True
            self.pos += 1
            if self.pos >= n or not ("0" <= text[self.pos] <= "9"):
                raise _JSONParseError()
            while self.pos < n and "0" <= text[self.pos] <= "9":
                self.pos += 1
        # exponent part
        c = self._peek(0)
        if c == "e" or c == "E":
            is_float = True
            self.pos += 1
            sign = self._peek(0)
            if sign == "+" or sign == "-":
                self.pos += 1
            if self.pos >= n or not ("0" <= text[self.pos] <= "9"):
                raise _JSONParseError()
            while self.pos < n and "0" <= text[self.pos] <= "9":
                self.pos += 1
        literal = text[start:self.pos]
        if is_float:
            return float(literal)
        return int(literal)

    def _match_literal(self, word, value):
        end = self.pos + len(word)
        if end <= self.n and self.text[self.pos:end] == word:
            self.pos = end
            return value
        raise _JSONParseError()


def parse(text: str):
    """Parse a JSON document into the equivalent Python object.

    Returns ``None`` for any input that is not valid JSON.
    """
    try:
        return _Parser(text).parse_document()
    except Exception:
        return None
