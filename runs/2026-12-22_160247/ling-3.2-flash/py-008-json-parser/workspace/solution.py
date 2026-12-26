"""A small, dependency-free JSON parser.

Exposes a single function `parse(text)` that converts a JSON document into the
equivalent Python object, or returns `None` when the input is not valid JSON.
"""

__all__ = ["parse"]

_WHITESPACE = " \t\n\r"

_SINGLE_CHAR_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}

_HEX_DIGITS = "0123456789abcdefABCDEF"


class _ParseError(Exception):
    """Internal signal used to abort parsing on malformed input."""


def parse(text):
    """Parse a JSON document and return the corresponding Python object.

    Returns ``None`` for any malformed input (trailing garbage, unterminated
    strings or containers, missing commas or colons, bare words, leading
    zeros, single quotes, trailing commas, ...).
    """
    if not isinstance(text, str):
        return None
    parser = _Parser(text)
    try:
        value = parser.parse_value()
        parser.skip_whitespace()
        if parser.pos != parser.length:
            raise _ParseError("trailing data after document")
        return value
    except _ParseError:
        return None
    except (RecursionError, ValueError, OverflowError):
        return None


class _Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.length = len(text)

    # -- helpers ---------------------------------------------------------

    def skip_whitespace(self):
        text = self.text
        length = self.length
        while self.pos < length and text[self.pos] in _WHITESPACE:
            self.pos += 1

    def _peek(self):
        if self.pos >= self.length:
            raise _ParseError("unexpected end of input")
        return self.text[self.pos]

    def _read_hex4(self):
        if self.pos + 4 > self.length:
            raise _ParseError("incomplete unicode escape")
        digits = self.text[self.pos:self.pos + 4]
        for d in digits:
            if d not in _HEX_DIGITS:
                raise _ParseError("invalid unicode escape")
        self.pos += 4
        return int(digits, 16)

    # -- value dispatch --------------------------------------------------

    def parse_value(self):
        self.skip_whitespace()
        c = self._peek()
        if c == "{":
            return self.parse_object()
        if c == "[":
            return self.parse_array()
        if c == '"':
            return self.parse_string()
        if c == "t":
            return self.parse_literal("true", True)
        if c == "f":
            return self.parse_literal("false", False)
        if c == "n":
            return self.parse_literal("null", None)
        if c == "-" or "0" <= c <= "9":
            return self.parse_number()
        raise _ParseError("unexpected character %r" % c)

    def parse_literal(self, word, value):
        if not self.text.startswith(word, self.pos):
            raise _ParseError("invalid literal")
        self.pos += len(word)
        return value

    # -- numbers ---------------------------------------------------------

    def parse_number(self):
        text = self.text
        length = self.length
        start = self.pos

        if text[self.pos] == "-":
            self.pos += 1
            if self.pos >= length:
                raise _ParseError("incomplete number")

        c = text[self.pos]
        if c == "0":
            self.pos += 1
        elif "1" <= c <= "9":
            self.pos += 1
            while self.pos < length and "0" <= text[self.pos] <= "9":
                self.pos += 1
        else:
            raise _ParseError("invalid number")

        is_float = False

        if self.pos < length and text[self.pos] == ".":
            is_float = True
            self.pos += 1
            if self.pos >= length or not ("0" <= text[self.pos] <= "9"):
                raise _ParseError("invalid fraction")
            while self.pos < length and "0" <= text[self.pos] <= "9":
                self.pos += 1

        if self.pos < length and text[self.pos] in "eE":
            is_float = True
            self.pos += 1
            if self.pos < length and text[self.pos] in "+-":
                self.pos += 1
            if self.pos >= length or not ("0" <= text[self.pos] <= "9"):
                raise _ParseError("invalid exponent")
            while self.pos < length and "0" <= text[self.pos] <= "9":
                self.pos += 1

        raw = text[start:self.pos]
        if is_float:
            return float(raw)
        return int(raw)

    # -- strings ---------------------------------------------------------

    def parse_string(self):
        # Caller guarantees self.text[self.pos] == '"'.
        self.pos += 1
        text = self.text
        length = self.length
        parts = []
        while True:
            if self.pos >= length:
                raise _ParseError("unterminated string")
            c = text[self.pos]
            if c == '"':
                self.pos += 1
                return "".join(parts)
            if c == "\\":
                self.pos += 1
                if self.pos >= length:
                    raise _ParseError("unterminated escape sequence")
                e = text[self.pos]
                if e in _SINGLE_CHAR_ESCAPES:
                    parts.append(_SINGLE_CHAR_ESCAPES[e])
                    self.pos += 1
                elif e == "u":
                    parts.append(self.parse_unicode_escape())
                else:
                    raise _ParseError("invalid escape sequence \\%s" % e)
            elif ord(c) < 0x20:
                raise _ParseError("unescaped control character in string")
            else:
                parts.append(c)
                self.pos += 1

    def parse_unicode_escape(self):
        # Caller guarantees self.text[self.pos] == 'u'.
        self.pos += 1
        code = self._read_hex4()
        if 0xD800 <= code <= 0xDBFF:
            # Possible surrogate pair: "\uD800-\uDBFF" followed by "\uDC00-\uDFFF".
            if (self.pos + 6 <= self.length
                    and self.text[self.pos] == "\\"
                    and self.text[self.pos + 1] == "u"):
                saved = self.pos
                self.pos += 2
                try:
                    low = self._read_hex4()
                except _ParseError:
                    self.pos = saved
                    return chr(code)
                if 0xDC00 <= low <= 0xDFFF:
                    return chr(0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00))
                self.pos = saved
        return chr(code)

    # -- containers ------------------------------------------------------

    def parse_object(self):
        self.pos += 1  # consume '{'
        obj = {}
        self.skip_whitespace()
        if self.pos < self.length and self.text[self.pos] == "}":
            self.pos += 1
            return obj
        while True:
            self.skip_whitespace()
            if self.pos >= self.length or self.text[self.pos] != '"':
                raise _ParseError("expected object key (string)")
            key = self.parse_string()
            self.skip_whitespace()
            if self.pos >= self.length or self.text[self.pos] != ":":
                raise _ParseError("expected ':' after object key")
            self.pos += 1
            obj[key] = self.parse_value()
            self.skip_whitespace()
            if self.pos >= self.length:
                raise _ParseError("unterminated object")
            c = self.text[self.pos]
            if c == ",":
                self.pos += 1
                continue
            if c == "}":
                self.pos += 1
                return obj
            raise _ParseError("expected ',' or '}' in object")

    def parse_array(self):
        self.pos += 1  # consume '['
        items = []
        self.skip_whitespace()
        if self.pos < self.length and self.text[self.pos] == "]":
            self.pos += 1
            return items
        while True:
            items.append(self.parse_value())
            self.skip_whitespace()
            if self.pos >= self.length:
                raise _ParseError("unterminated array")
            c = self.text[self.pos]
            if c == ",":
                self.pos += 1
                continue
            if c == "]":
                self.pos += 1
                return items
            raise _ParseError("expected ',' or ']' in array")
