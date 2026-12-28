class _InvalidJSON(Exception):
    pass


class _Parser:
    def __init__(self, text):
        self.text = text
        self.length = len(text)
        self.pos = 0

    def skip_whitespace(self):
        text = self.text
        length = self.length
        pos = self.pos
        while pos < length and text[pos] in " \t\r\n":
            pos += 1
        self.pos = pos

    def parse(self):
        self.skip_whitespace()
        value = self.parse_value()
        self.skip_whitespace()
        if self.pos != self.length:
            raise _InvalidJSON
        return value

    def parse_value(self):
        self.skip_whitespace()
        if self.pos >= self.length:
            raise _InvalidJSON

        ch = self.text[self.pos]
        if ch == "{":
            return self.parse_object()
        if ch == "[":
            return self.parse_array()
        if ch == '"':
            return self.parse_string()
        if ch == "-" or "0" <= ch <= "9":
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
        raise _InvalidJSON

    def parse_object(self):
        self.pos += 1  # '{'
        result = {}
        self.skip_whitespace()

        if self.pos < self.length and self.text[self.pos] == "}":
            self.pos += 1
            return result

        while True:
            self.skip_whitespace()
            if self.pos >= self.length or self.text[self.pos] != '"':
                raise _InvalidJSON
            key = self.parse_string()

            self.skip_whitespace()
            if self.pos >= self.length or self.text[self.pos] != ":":
                raise _InvalidJSON
            self.pos += 1

            result[key] = self.parse_value()
            self.skip_whitespace()

            if self.pos >= self.length:
                raise _InvalidJSON
            ch = self.text[self.pos]
            if ch == "}":
                self.pos += 1
                return result
            if ch != ",":
                raise _InvalidJSON
            self.pos += 1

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
                raise _InvalidJSON
            ch = self.text[self.pos]
            if ch == "]":
                self.pos += 1
                return result
            if ch != ",":
                raise _InvalidJSON
            self.pos += 1

    def parse_string(self):
        self.pos += 1  # opening quote
        parts = []
        text = self.text
        length = self.length

        escapes = {
            '"': '"',
            "\\": "\\",
            "/": "/",
            "b": "\b",
            "f": "\f",
            "n": "\n",
            "r": "\r",
            "t": "\t",
        }

        while self.pos < length:
            ch = text[self.pos]
            self.pos += 1

            if ch == '"':
                return "".join(parts)

            if ch == "\\":
                if self.pos >= length:
                    raise _InvalidJSON
                escape = text[self.pos]
                self.pos += 1

                if escape == "u":
                    if self.pos + 4 > length:
                        raise _InvalidJSON
                    hex_digits = text[self.pos:self.pos + 4]
                    if not self._is_hex(hex_digits):
                        raise _InvalidJSON
                    code = int(hex_digits, 16)
                    self.pos += 4

                    # Combine a UTF-16 surrogate pair when present. Unpaired
                    # surrogates are retained, as allowed by JSON's grammar.
                    if 0xD800 <= code <= 0xDBFF:
                        if (
                            self.pos + 6 <= length
                            and text[self.pos:self.pos + 2] == "\\u"
                        ):
                            low_hex = text[self.pos + 2:self.pos + 6]
                            if self._is_hex(low_hex):
                                low = int(low_hex, 16)
                                if 0xDC00 <= low <= 0xDFFF:
                                    self.pos += 6
                                    code = (
                                        0x10000
                                        + ((code - 0xD800) << 10)
                                        + (low - 0xDC00)
                                    )

                    parts.append(chr(code))
                elif escape in escapes:
                    parts.append(escapes[escape])
                else:
                    raise _InvalidJSON
            else:
                if ord(ch) < 0x20:
                    raise _InvalidJSON
                parts.append(ch)

        raise _InvalidJSON

    @staticmethod
    def _is_hex(value):
        if len(value) != 4:
            return False
        for ch in value:
            if ch not in "0123456789abcdefABCDEF":
                return False
        return True

    def parse_number(self):
        start = self.pos
        text = self.text
        length = self.length

        if text[self.pos] == "-":
            self.pos += 1
            if self.pos >= length:
                raise _InvalidJSON

        # Integer part: either a single zero or a nonzero digit followed by digits.
        if text[self.pos] == "0":
            self.pos += 1
        elif "1" <= text[self.pos] <= "9":
            self.pos += 1
            while self.pos < length and "0" <= text[self.pos] <= "9":
                self.pos += 1
        else:
            raise _InvalidJSON

        is_float = False

        if self.pos < length and text[self.pos] == ".":
            is_float = True
            self.pos += 1
            fraction_start = self.pos
            while self.pos < length and "0" <= text[self.pos] <= "9":
                self.pos += 1
            if self.pos == fraction_start:
                raise _InvalidJSON

        if self.pos < length and text[self.pos] in "eE":
            is_float = True
            self.pos += 1
            if self.pos < length and text[self.pos] in "+-":
                self.pos += 1
            exponent_start = self.pos
            while self.pos < length and "0" <= text[self.pos] <= "9":
                self.pos += 1
            if self.pos == exponent_start:
                raise _InvalidJSON

        token = text[start:self.pos]
        if is_float:
            return float(token)
        return self._decimal_to_int(token)

    @staticmethod
    def _decimal_to_int(token):
        # Chunking avoids Python's digit limit for int(string) on very long integers.
        negative = token[0] == "-"
        digits = token[1:] if negative else token

        result = 0
        position = 0
        first_size = len(digits) % 9
        if first_size:
            result = int(digits[:first_size])
            position = first_size

        while position < len(digits):
            result = result * 1_000_000_000 + int(digits[position:position + 9])
            position += 9

        return -result if negative else result


def parse(text: str):
    if not isinstance(text, str):
        return None
    try:
        return _Parser(text).parse()
    except (_InvalidJSON, RecursionError, ValueError, OverflowError):
        return None
