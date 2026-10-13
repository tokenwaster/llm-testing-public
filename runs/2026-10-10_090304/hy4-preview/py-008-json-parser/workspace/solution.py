_ERROR = object()


class _JSONParser:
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

    __slots__ = ("s", "i", "n")

    def __init__(self, text: str):
        self.s = text
        self.i = 0
        self.n = len(text)

    def parse(self):
        value = self._parse_value()
        if value is _ERROR:
            return None

        self._skip_ws()
        if self.i != self.n:
            return None

        return value

    def _skip_ws(self):
        while self.i < self.n and self.s[self.i] in " \t\n\r":
            self.i += 1

    def _peek(self):
        return self.s[self.i] if self.i < self.n else ""

    def _digit_at(self, pos):
        return pos < self.n and "0" <= self.s[pos] <= "9"

    def _parse_value(self):
        self._skip_ws()

        if self.i >= self.n:
            return _ERROR

        ch = self.s[self.i]

        if ch == "{":
            return self._parse_object()
        if ch == "[":
            return self._parse_array()
        if ch == '"':
            return self._parse_string()
        if ch == "t":
            return self._parse_literal("true", True)
        if ch == "f":
            return self._parse_literal("false", False)
        if ch == "n":
            return self._parse_literal("null", None)
        if ch == "-" or "0" <= ch <= "9":
            return self._parse_number()

        return _ERROR

    def _parse_literal(self, word, value):
        if self.s.startswith(word, self.i):
            self.i += len(word)
            return value
        return _ERROR

    def _parse_string(self):
        if self._peek() != '"':
            return _ERROR

        self.i += 1
        out = []

        while True:
            if self.i >= self.n:
                return _ERROR

            ch = self.s[self.i]

            if ch == '"':
                self.i += 1
                return "".join(out)

            if ch == "\\":
                self.i += 1
                if self.i >= self.n:
                    return _ERROR

                esc = self.s[self.i]
                self.i += 1

                if esc == "u":
                    code = self._read_hex4()
                    if code is None:
                        return _ERROR

                    if 0xD800 <= code <= 0xDBFF and self.s.startswith("\\u", self.i):
                        save = self.i
                        self.i += 2
                        low = self._read_hex4()

                        if low is None:
                            return _ERROR

                        if 0xDC00 <= low <= 0xDFFF:
                            code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                        else:
                            self.i = save

                    out.append(chr(code))
                else:
                    if esc not in self._ESCAPES:
                        return _ERROR
                    out.append(self._ESCAPES[esc])
            else:
                if ord(ch) < 0x20:
                    return _ERROR
                out.append(ch)
                self.i += 1

    def _read_hex4(self):
        if self.i + 4 > self.n:
            return None

        part = self.s[self.i:self.i + 4]

        for ch in part:
            if not (
                "0" <= ch <= "9"
                or "a" <= ch <= "f"
                or "A" <= ch <= "F"
            ):
                return None

        self.i += 4
        return int(part, 16)

    def _parse_number(self):
        start = self.i

        if self.s[self.i] == "-":
            self.i += 1

        if not self._digit_at(self.i):
            return _ERROR

        if self.s[self.i] == "0":
            self.i += 1
            if self._digit_at(self.i):
                return _ERROR
        else:
            while self._digit_at(self.i):
                self.i += 1

        is_int = True

        if self._peek() == ".":
            is_int = False
            self.i += 1

            if not self._digit_at(self.i):
                return _ERROR

            while self._digit_at(self.i):
                self.i += 1

        ch = self._peek()
        if ch in ("e", "E"):
            is_int = False
            self.i += 1

            ch = self._peek()
            if ch in ("+", "-"):
                self.i += 1

            if not self._digit_at(self.i):
                return _ERROR

            while self._digit_at(self.i):
                self.i += 1

        text = self.s[start:self.i]

        if is_int:
            return int(text)
        return float(text)

    def _parse_array(self):
        self.i += 1
        result = []

        self._skip_ws()
        if self._peek() == "]":
            self.i += 1
            return result

        while True:
            self._skip_ws()
            value = self._parse_value()
            if value is _ERROR:
                return _ERROR
            result.append(value)

            self._skip_ws()
            ch = self._peek()

            if ch == ",":
                self.i += 1
                continue
            if ch == "]":
                self.i += 1
                return result

            return _ERROR

    def _parse_object(self):
        self.i += 1
        result = {}

        self._skip_ws()
        if self._peek() == "}":
            self.i += 1
            return result

        while True:
            self._skip_ws()

            if self._peek() != '"':
                return _ERROR

            key = self._parse_string()
            if key is _ERROR:
                return _ERROR

            self._skip_ws()
            if self._peek() != ":":
                return _ERROR
            self.i += 1

            value = self._parse_value()
            if value is _ERROR:
                return _ERROR

            result[key] = value

            self._skip_ws()
            ch = self._peek()

            if ch == ",":
                self.i += 1
                continue
            if ch == "}":
                self.i += 1
                return result

            return _ERROR


def parse(text: str):
    if not isinstance(text, str):
        return None
    return _JSONParser(text).parse()
