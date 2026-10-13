class _Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.failure = object()

    def whitespace(self):
        text = self.text
        while self.pos < len(text) and text[self.pos] in " \t\r\n":
            self.pos += 1

    def parse_value(self):
        self.whitespace()
        if self.pos >= len(self.text):
            return self.failure

        char = self.text[self.pos]
        if char == '"':
            return self.parse_string()
        if char == "{":
            return self.parse_object()
        if char == "[":
            return self.parse_array()
        if char == "t":
            return self.parse_literal("true", True)
        if char == "f":
            return self.parse_literal("false", False)
        if char == "n":
            return self.parse_literal("null", None)
        if char == "-" or "0" <= char <= "9":
            return self.parse_number()
        return self.failure

    def parse_literal(self, literal, value):
        if self.text.startswith(literal, self.pos):
            self.pos += len(literal)
            return value
        return self.failure

    def parse_string(self):
        self.pos += 1
        result = []
        text = self.text

        while self.pos < len(text):
            char = text[self.pos]
            self.pos += 1

            if char == '"':
                return "".join(result)

            if ord(char) < 0x20:
                return self.failure

            if char != "\\":
                result.append(char)
                continue

            if self.pos >= len(text):
                return self.failure

            escape = text[self.pos]
            self.pos += 1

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
            if escape in escapes:
                result.append(escapes[escape])
                continue

            if escape != "u" or self.pos + 4 > len(text):
                return self.failure

            digits = text[self.pos:self.pos + 4]
            if any(c not in "0123456789abcdefABCDEF" for c in digits):
                return self.failure
            codepoint = int(digits, 16)
            self.pos += 4

            if 0xD800 <= codepoint <= 0xDBFF:
                if text.startswith("\\u", self.pos) and self.pos + 6 <= len(text):
                    low_digits = text[self.pos + 2:self.pos + 6]
                    if all(c in "0123456789abcdefABCDEF" for c in low_digits):
                        low = int(low_digits, 16)
                        if 0xDC00 <= low <= 0xDFFF:
                            codepoint = 0x10000 + ((codepoint - 0xD800) << 10) + (low - 0xDC00)
                            self.pos += 6

            result.append(chr(codepoint))

        return self.failure

    def parse_number(self):
        start = self.pos
        text = self.text

        if self.pos < len(text) and text[self.pos] == "-":
            self.pos += 1
            if self.pos >= len(text):
                return self.failure

        if self.pos < len(text) and text[self.pos] == "0":
            self.pos += 1
        elif self.pos < len(text) and "1" <= text[self.pos] <= "9":
            while self.pos < len(text) and "0" <= text[self.pos] <= "9":
                self.pos += 1
        else:
            return self.failure

        is_float = False

        if self.pos < len(text) and text[self.pos] == ".":
            is_float = True
            self.pos += 1
            fraction_start = self.pos
            while self.pos < len(text) and "0" <= text[self.pos] <= "9":
                self.pos += 1
            if self.pos == fraction_start:
                return self.failure

        if self.pos < len(text) and text[self.pos] in "eE":
            is_float = True
            self.pos += 1
            if self.pos < len(text) and text[self.pos] in "+-":
                self.pos += 1
            exponent_start = self.pos
            while self.pos < len(text) and "0" <= text[self.pos] <= "9":
                self.pos += 1
            if self.pos == exponent_start:
                return self.failure

        number = text[start:self.pos]
        return float(number) if is_float else int(number)

    def parse_array(self):
        self.pos += 1
        self.whitespace()
        result = []

        if self.pos < len(self.text) and self.text[self.pos] == "]":
            self.pos += 1
            return result

        while True:
            value = self.parse_value()
            if value is self.failure:
                return self.failure
            result.append(value)
            self.whitespace()

            if self.pos >= len(self.text):
                return self.failure
            char = self.text[self.pos]
            self.pos += 1
            if char == "]":
                return result
            if char != ",":
                return self.failure
            self.whitespace()

    def parse_object(self):
        self.pos += 1
        self.whitespace()
        result = {}

        if self.pos < len(self.text) and self.text[self.pos] == "}":
            self.pos += 1
            return result

        while True:
            if self.pos >= len(self.text) or self.text[self.pos] != '"':
                return self.failure
            key = self.parse_string()
            if key is self.failure:
                return self.failure

            self.whitespace()
            if self.pos >= len(self.text) or self.text[self.pos] != ":":
                return self.failure
            self.pos += 1

            value = self.parse_value()
            if value is self.failure:
                return self.failure
            result[key] = value
            self.whitespace()

            if self.pos >= len(self.text):
                return self.failure
            char = self.text[self.pos]
            self.pos += 1
            if char == "}":
                return result
            if char != ",":
                return self.failure
            self.whitespace()


def parse(text: str):
    if not isinstance(text, str):
        return None

    parser = _Parser(text)
    try:
        value = parser.parse_value()
        if value is parser.failure:
            return None
        parser.whitespace()
        if parser.pos != len(text):
            return None
        return value
    except (ValueError, OverflowError, RecursionError):
        return None
