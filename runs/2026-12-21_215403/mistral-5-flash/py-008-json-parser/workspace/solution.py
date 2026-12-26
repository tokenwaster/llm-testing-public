class _InvalidJSON(Exception):
    pass


class _Parser:
    _HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
    _DIGITS = frozenset("0123456789")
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

    def __init__(self, text):
        self.text = text
        self.length = len(text)
        self.pos = 0

    def fail(self):
        raise _InvalidJSON

    def skip_whitespace(self):
        while self.pos < self.length and self.text[self.pos] in " \t\n\r":
            self.pos += 1

    def parse_value(self):
        self.skip_whitespace()
        if self.pos >= self.length:
            self.fail()

        ch = self.text[self.pos]
        if ch == "{":
            return self.parse_object()
        if ch == "[":
            return self.parse_array()
        if ch == '"':
            return self.parse_string()
        if ch == "-" or ch in self._DIGITS:
            return self.parse_number()

        if self.text.startswith("true", self.pos):
            self.pos += 4
            return True
        if self.text.startswith("false", self.pos):
            self.pos += 5
            return False
        if self.text.startswith("null", self.pos):
            self.pos += 4
            return None

        self.fail()

    def parse_object(self):
        self.pos += 1  # Consume '{'.
        result = {}
        self.skip_whitespace()

        if self.pos < self.length and self.text[self.pos] == "}":
            self.pos += 1
            return result

        while True:
            if self.pos >= self.length or self.text[self.pos] != '"':
                self.fail()
            key = self.parse_string()

            self.skip_whitespace()
            if self.pos >= self.length or self.text[self.pos] != ":":
                self.fail()
            self.pos += 1

            result[key] = self.parse_value()
            self.skip_whitespace()

            if self.pos >= self.length:
                self.fail()
            ch = self.text[self.pos]
            if ch == "}":
                self.pos += 1
                return result
            if ch != ",":
                self.fail()
            self.pos += 1
            self.skip_whitespace()

    def parse_array(self):
        self.pos += 1  # Consume '['.
        result = []
        self.skip_whitespace()

        if self.pos < self.length and self.text[self.pos] == "]":
            self.pos += 1
            return result

        while True:
            result.append(self.parse_value())
            self.skip_whitespace()

            if self.pos >= self.length:
                self.fail()
            ch = self.text[self.pos]
            if ch == "]":
                self.pos += 1
                return result
            if ch != ",":
                self.fail()
            self.pos += 1

    def read_hex4(self):
        end = self.pos + 4
        if end > self.length:
            self.fail()
        digits = self.text[self.pos:end]
        if any(ch not in self._HEX_DIGITS for ch in digits):
            self.fail()
        self.pos = end
        return int(digits, 16)

    def parse_string(self):
        self.pos += 1  # Consume the opening quote.
        chars = []

        while self.pos < self.length:
            ch = self.text[self.pos]

            if ch == '"':
                self.pos += 1
                return "".join(chars)

            if ch == "\\":
                self.pos += 1
                if self.pos >= self.length:
                    self.fail()
                escape = self.text[self.pos]
                self.pos += 1

                if escape in self._ESCAPES:
                    chars.append(self._ESCAPES[escape])
                    continue
                if escape != "u":
                    self.fail()

                code = self.read_hex4()

                # Combine a UTF-16 surrogate pair when one is present.
                if (
                    0xD800 <= code <= 0xDBFF
                    and self.text.startswith("\\u", self.pos)
                    and self.pos + 6 <= self.length
                ):
                    low_digits = self.text[self.pos + 2:self.pos + 6]
                    if all(c in self._HEX_DIGITS for c in low_digits):
                        low = int(low_digits, 16)
                        if 0xDC00 <= low <= 0xDFFF:
                            self.pos += 6
                            combined = (
                                0x10000
                                + ((code - 0xD800) << 10)
                                + (low - 0xDC00)
                            )
                            chars.append(chr(combined))
                            continue

                chars.append(chr(code))
                continue

            if ord(ch) < 0x20:
                self.fail()
            chars.append(ch)
            self.pos += 1

        self.fail()

    def parse_number(self):
        start = self.pos

        if self.text[self.pos] == "-":
            self.pos += 1
            if self.pos >= self.length:
                self.fail()

        if self.text[self.pos] == "0":
            self.pos += 1
            if self.pos < self.length and self.text[self.pos] in self._DIGITS:
                self.fail()
        elif self.text[self.pos] in "123456789":
            self.pos += 1
            while self.pos < self.length and self.text[self.pos] in self._DIGITS:
                self.pos += 1
        else:
            self.fail()

        is_float = False

        if self.pos < self.length and self.text[self.pos] == ".":
            is_float = True
            self.pos += 1
            if self.pos >= self.length or self.text[self.pos] not in self._DIGITS:
                self.fail()
            while self.pos < self.length and self.text[self.pos] in self._DIGITS:
                self.pos += 1

        if self.pos < self.length and self.text[self.pos] in "eE":
            is_float = True
            self.pos += 1
            if self.pos < self.length and self.text[self.pos] in "+-":
                self.pos += 1
            if self.pos >= self.length or self.text[self.pos] not in self._DIGITS:
                self.fail()
            while self.pos < self.length and self.text[self.pos] in self._DIGITS:
                self.pos += 1

        token = self.text[start:self.pos]

        if is_float:
            try:
                return float(token)
            except (ValueError, OverflowError):
                self.fail()

        # Accumulate manually so valid integers are not subject to Python's
        # string-to-int digit limit.
        negative = token[0] == "-"
        digits = token[1:] if negative else token
        value = 0
        for digit in digits:
            value = value * 10 + (ord(digit) - ord("0"))
        return -value if negative else value


def parse(text: str):
    if not isinstance(text, str):
        return None

    try:
        parser = _Parser(text)
        value = parser.parse_value()
        parser.skip_whitespace()
        if parser.pos != parser.length:
            raise _InvalidJSON
        return value
    except (_InvalidJSON, RecursionError):
        return None
