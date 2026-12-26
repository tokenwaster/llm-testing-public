import re


_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_HEX = frozenset("0123456789abcdefABCDEF")


def parse(text: str):
    if not isinstance(text, str):
        return None

    length = len(text)
    pos = 0

    def whitespace():
        nonlocal pos
        while pos < length and text[pos] in " \t\r\n":
            pos += 1

    def string():
        nonlocal pos
        pos += 1
        parts = []
        escapes = {
            '"': '"', "\\": "\\", "/": "/", "b": "\b",
            "f": "\f", "n": "\n", "r": "\r", "t": "\t",
        }
        while pos < length:
            char = text[pos]
            pos += 1
            if char == '"':
                return "".join(parts)
            if ord(char) < 0x20:
                raise ValueError
            if char != "\\":
                parts.append(char)
                continue
            if pos >= length:
                raise ValueError
            escape = text[pos]
            pos += 1
            if escape in escapes:
                parts.append(escapes[escape])
            elif escape == "u":
                digits = text[pos:pos + 4]
                if len(digits) != 4 or any(c not in _HEX for c in digits):
                    raise ValueError
                code = int(digits, 16)
                pos += 4
                if 0xD800 <= code <= 0xDBFF and text[pos:pos + 2] == "\\u":
                    low_digits = text[pos + 2:pos + 6]
                    if len(low_digits) == 4 and all(c in _HEX for c in low_digits):
                        low = int(low_digits, 16)
                        if 0xDC00 <= low <= 0xDFFF:
                            code = 0x10000 + ((code - 0xD800) << 10) + low - 0xDC00
                            pos += 6
                parts.append(chr(code))
            else:
                raise ValueError
        raise ValueError

    def value():
        nonlocal pos
        whitespace()
        if pos >= length:
            raise ValueError
        char = text[pos]
        if char == '"':
            return string()
        if char == "[":
            pos += 1
            result = []
            whitespace()
            if pos < length and text[pos] == "]":
                pos += 1
                return result
            while True:
                result.append(value())
                whitespace()
                if pos >= length:
                    raise ValueError
                if text[pos] == "]":
                    pos += 1
                    return result
                if text[pos] != ",":
                    raise ValueError
                pos += 1
        if char == "{":
            pos += 1
            result = {}
            whitespace()
            if pos < length and text[pos] == "}":
                pos += 1
                return result
            while True:
                whitespace()
                if pos >= length or text[pos] != '"':
                    raise ValueError
                key = string()
                whitespace()
                if pos >= length or text[pos] != ":":
                    raise ValueError
                pos += 1
                result[key] = value()
                whitespace()
                if pos >= length:
                    raise ValueError
                if text[pos] == "}":
                    pos += 1
                    return result
                if text[pos] != ",":
                    raise ValueError
                pos += 1
        for literal, result in (("true", True), ("false", False), ("null", None)):
            if text.startswith(literal, pos):
                pos += len(literal)
                return result
        match = _NUMBER.match(text, pos)
        if match:
            token = match.group()
            pos = match.end()
            if "." in token or "e" in token or "E" in token:
                return float(token)
            # Build in chunks to avoid Python's decimal-string conversion limit.
            negative = token.startswith("-")
            digits = token[1:] if negative else token
            number = 0
            for start in range(0, len(digits), 9):
                chunk = digits[start:start + 9]
                number = number * (10 ** len(chunk)) + int(chunk)
            return -number if negative else number
        raise ValueError

    try:
        result = value()
        whitespace()
        return result if pos == length else None
    except (ValueError, OverflowError, RecursionError):
        return None
