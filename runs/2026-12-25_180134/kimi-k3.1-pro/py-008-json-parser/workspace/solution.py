class _InvalidJSON(Exception):
    pass


class _Parser:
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
    _HEX_DIGITS = frozenset("0123456789abcdefABCDEF")

    def __init__(self, text):
        self.text = text
        self.length = len(text)
        self.index = 0

    def fail(self):
        raise _InvalidJSON()

    def skip_whitespace(self):
        while self.index < self.length:
            if self.text[self.index] not in " \t\n\r":
                break
            self.index += 1

    def parse_document(self):
        self.skip_whitespace()
        value = self.parse_value()
        self.skip_whitespace()
        if self.index != self.length:
            self.fail()
        return value

    def parse_value(self):
        self.skip_whitespace()
        if self.index >= self.length:
            self.fail()

        char = self.text[self.index]
        if char == "{":
            return self.parse_object()
        if char == "[":
            return self.parse_array()
        if char == '"':
            return self.parse_string()
        if char == "t":
            return self.parse_literal("true", True)
        if char == "f":
            return self.parse_literal("false", False)
        if char == "n":
            return self.parse_literal("null", None)
        if char == "-" or "0" <= char <= "9":
            return self.parse_number()
        self.fail()

    def parse_literal(self, literal, value):
        if not self.text.startswith(literal, self.index):
            self.fail()
        self.index += len(literal)
        return value

    def parse_object(self):
        result = {}
        self.index += 1
        self.skip_whitespace()

        if self.index < self.length and self.text[self.index] == "}":
            self.index += 1
            return result

        while True:
            if self.index >= self.length or self.text[self.index] != '"':
                self.fail()
            key = self.parse_string()

            self.skip_whitespace()
            if self.index >= self.length or self.text[self.index] != ":":
                self.fail()
            self.index += 1

            result[key] = self.parse_value()
            self.skip_whitespace()

            if self.index >= self.length:
                self.fail()
            char = self.text[self.index]
            if char == "}":
                self.index += 1
                return result
            if char != ",":
                self.fail()

            self.index += 1
            self.skip_whitespace()

    def parse_array(self):
        result = []
        self.index += 1
        self.skip_whitespace()

        if self.index < self.length and self.text[self.index] == "]":
            self.index += 1
            return result

        while True:
            result.append(self.parse_value())
            self.skip_whitespace()

            if self.index >= self.length:
                self.fail()
            char = self.text[self.index]
            if char == "]":
                self.index += 1
                return result
            if char != ",":
                self.fail()

            self.index += 1
            self.skip_whitespace()

    def read_hex_code_unit(self):
        end = self.index + 4
        if end > self.length:
            self.fail()
        digits = self.text[self.index:end]
        if any(char not in self._HEX_DIGITS for char in digits):
            self.fail()
        self.index = end
        return int(digits, 16)

    def parse_string(self):
        self.index += 1
        pieces = []

        while self.index < self.length:
            char = self.text[self.index]

            if char == '"':
                self.index += 1
                return "".join(pieces)

            if char == "\\":
                self.index += 1
                if self.index >= self.length:
                    self.fail()

                escape = self.text[self.index]
                self.index += 1

                if escape in self._ESCAPES:
                    pieces.append(self._ESCAPES[escape])
                    continue

                if escape != "u":
                    self.fail()

                code_unit = self.read_hex_code_unit()

                # Combine a UTF-16 surrogate pair when one is present.
                if (
                    0xD800 <= code_unit <= 0xDBFF
                    and self.text.startswith("\\u", self.index)
                    and self.index + 6 <= self.length
                ):
                    digits = self.text[self.index + 2:self.index + 6]
                    if all(char in self._HEX_DIGITS for char in digits):
                        low_surrogate = int(digits, 16)
                        if 0xDC00 <= low_surrogate <= 0xDFFF:
                            self.index += 6
                            code_point = (
                                0x10000
                                + ((code_unit - 0xD800) << 10)
                                + (low_surrogate - 0xDC00)
                            )
                            pieces.append(chr(code_point))
                            continue

                pieces.append(chr(code_unit))
                continue

            if ord(char) < 0x20:
                self.fail()

            pieces.append(char)
            self.index += 1

        self.fail()

    def parse_number(self):
        start = self.index

        if self.text[self.index] == "-":
            self.index += 1
            if self.index >= self.length:
                self.fail()

        char = self.text[self.index]
        if char == "0":
            self.index += 1
            if (
                self.index < self.length
                and "0" <= self.text[self.index] <= "9"
            ):
                self.fail()
        elif "1" <= char <= "9":
            self.index += 1
            while (
                self.index < self.length
                and "0" <= self.text[self.index] <= "9"
            ):
                self.index += 1
        else:
            self.fail()

        is_float = False

        if self.index < self.length and self.text[self.index] == ".":
            is_float = True
            self.index += 1
            if (
                self.index >= self.length
                or not "0" <= self.text[self.index] <= "9"
            ):
                self.fail()
            while (
                self.index < self.length
                and "0" <= self.text[self.index] <= "9"
            ):
                self.index += 1

        if self.index < self.length and self.text[self.index] in "eE":
            is_float = True
            self.index += 1
            if (
                self.index < self.length
                and self.text[self.index] in "+-"
            ):
                self.index += 1
            if (
                self.index >= self.length
                or not "0" <= self.text[self.index] <= "9"
            ):
                self.fail()
            while (
                self.index < self.length
                and "0" <= self.text[self.index] <= "9"
            ):
                self.index += 1

        token = self.text[start:self.index]
        if is_float:
            return float(token)

        try:
            return int(token)
        except ValueError:
            # Support integers longer than Python's optional string-to-int
            # conversion limit while retaining the normal fast path above.
            negative = token.startswith("-")
            digits = token[1:] if negative else token
            value = 0
            for digit in digits:
                value = value * 10 + (ord(digit) - ord("0"))
            return -value if negative else value


def parse(text: str):
    if not isinstance(text, str):
        return None
    try:
        return _Parser(text).parse_document()
    except (_InvalidJSON, RecursionError, ValueError, OverflowError):
        return None
