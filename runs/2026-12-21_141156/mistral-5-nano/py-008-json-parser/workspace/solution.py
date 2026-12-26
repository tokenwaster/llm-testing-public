class _ParseError(Exception):
    pass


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

_HEX_DIGITS = "0123456789abcdefABCDEF"


class _Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.length = len(text)

    def skip_whitespace(self):
        while self.pos < self.length and self.text[self.pos] in " \t\n\r":
            self.pos += 1

    def parse_value(self):
        self.skip_whitespace()
        if self.pos >= self.length:
            raise _ParseError

        ch = self.text[self.pos]
        if ch == '"':
            return self.parse_string()
        if ch == "{":
            return self.parse_object()
        if ch == "[":
            return self.parse_array()
        if ch == "t":
            self.parse_literal("true")
            return True
        if ch == "f":
            self.parse_literal("false")
            return False
        if ch == "n":
            self.parse_literal("null")
            return None
        if ch == "-" or "0" <= ch <= "9":
            return self.parse_number()
        raise _ParseError

    def parse_literal(self, literal):
        if not self.text.startswith(literal, self.pos):
            raise _ParseError
        self.pos += len(literal)

    def parse_string(self):
        self.pos += 1  # Opening quote
        parts = []

        while self.pos < self.length:
            ch = self.text[self.pos]

            if ch == '"':
                self.pos += 1
                return "".join(parts)

            if ch == "\\":
                self.pos += 1
                if self.pos >= self.length:
                    raise _ParseError

                escape = self.text[self.pos]
                self.pos += 1

                if escape in _ESCAPES:
                    parts.append(_ESCAPES[escape])
                    continue

                if escape != "u":
                    raise _ParseError

                code = self.read_hex4()

                # Combine a UTF-16 surrogate pair when one is present.
                if (
                    0xD800 <= code <= 0xDBFF
                    and self.text.startswith("\\u", self.pos)
                ):
                    low = self.hex4_value(self.pos + 2)
                    if low is not None and 0xDC00 <= low <= 0xDFFF:
                        self.pos += 6
                        code = (
                            0x10000
                            + ((code - 0xD800) << 10)
                            + (low - 0xDC00)
                        )

                parts.append(chr(code))
                continue

            if ord(ch) < 0x20:
                raise _ParseError

            parts.append(ch)
            self.pos += 1

        raise _ParseError

    def hex4_value(self, start):
        end = start + 4
        if end > self.length:
            return None
        digits = self.text[start:end]
        if any(ch not in _HEX_DIGITS for ch in digits):
            return None
        return int(digits, 16)

    def read_hex4(self):
        value = self.hex4_value(self.pos)
        if value is None:
            raise _ParseError
        self.pos += 4
        return value

    def parse_number(self):
        start = self.pos

        if self.text[self.pos] == "-":
            self.pos += 1
            if self.pos >= self.length:
                raise _ParseError

        if self.pos >= self.length:
            raise _ParseError

        ch = self.text[self.pos]
        if ch == "0":
            self.pos += 1
            if (
                self.pos < self.length
                and "0" <= self.text[self.pos] <= "9"
            ):
                raise _ParseError
        elif "1" <= ch <= "9":
            self.pos += 1
            while (
                self.pos < self.length
                and "0" <= self.text[self.pos] <= "9"
            ):
                self.pos += 1
        else:
            raise _ParseError

        is_integer = True

        if self.pos < self.length and self.text[self.pos] == ".":
            is_integer = False
            self.pos += 1
            if (
                self.pos >= self.length
                or not "0" <= self.text[self.pos] <= "9"
            ):
                raise _ParseError
            while (
                self.pos < self.length
                and "0" <= self.text[self.pos] <= "9"
            ):
                self.pos += 1

        if self.pos < self.length and self.text[self.pos] in "eE":
            is_integer = False
            self.pos += 1
            if self.pos < self.length and self.text[self.pos] in "+-":
                self.pos += 1
            if (
                self.pos >= self.length
                or not "0" <= self.text[self.pos] <= "9"
            ):
                raise _ParseError
            while (
                self.pos < self.length
                and "0" <= self.text[self.pos] <= "9"
            ):
                self.pos += 1

        token = self.text[start:self.pos]
        return int(token) if is_integer else float(token)

    def parse_array(self):
        self.pos += 1  # '['
        result = []
        self.skip_whitespace()

        if self.pos < self.length and self.text[self.pos] == "]":
            self.pos += 1
            return result

        while True:
            result.append(self.parse_value())
            self.skip_whitespace()

            if self.pos >= self.length:
                raise _ParseError

            ch = self.text[self.pos]
            if ch == "]":
                self.pos += 1
                return result
            if ch != ",":
                raise _ParseError
            self.pos += 1

    def parse_object(self):
        self.pos += 1  # '{'
        result = {}
        self.skip_whitespace()

        if self.pos < self.length and self.text[self.pos] == "}":
            self.pos += 1
            return result

        while True:
            self.skip_whitespace()
            if (
                self.pos >= self.length
                or self.text[self.pos] != '"'
            ):
                raise _ParseError

            key = self.parse_string()

            self.skip_whitespace()
            if (
                self.pos >= self.length
                or self.text[self.pos] != ":"
            ):
                raise _ParseError
            self.pos += 1

            result[key] = self.parse_value()
            self.skip_whitespace()

            if self.pos >= self.length:
                raise _ParseError

            ch = self.text[self.pos]
            if ch == "}":
                self.pos += 1
                return result
            if ch != ",":
                raise _ParseError
            self.pos += 1


def parse(text: str):
    if not isinstance(text, str):
        return None

    parser = _Parser(text)
    try:
        value = parser.parse_value()
        parser.skip_whitespace()
        if parser.pos != parser.length:
            return None
        return value
    except (_ParseError, ValueError, OverflowError, RecursionError):
        return None
