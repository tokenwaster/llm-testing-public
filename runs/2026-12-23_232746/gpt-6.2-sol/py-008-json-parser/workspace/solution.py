import re


_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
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


def parse(text: str):
    pos = 0
    end = len(text)
    # Each frame holds an open container and whether it has no members yet.
    stack = []

    def skip_whitespace():
        nonlocal pos
        while pos < end and text[pos] in " \t\n\r":
            pos += 1

    def consume(char):
        nonlocal pos
        if pos < end and text[pos] == char:
            pos += 1
            return True
        return False

    def read_hex(start):
        digits = text[start:start + 4]
        if len(digits) != 4 or any(char not in _HEX_DIGITS for char in digits):
            raise ValueError
        return int(digits, 16)

    def read_string():
        nonlocal pos
        if not consume('"'):
            raise ValueError
        parts = []
        start = pos
        while pos < end:
            char = text[pos]
            if char == '"':
                parts.append(text[start:pos])
                pos += 1
                return "".join(parts)
            if ord(char) < 0x20:
                raise ValueError
            if char != "\\":
                pos += 1
                continue

            parts.append(text[start:pos])
            pos += 1
            if pos == end:
                raise ValueError
            escape = text[pos]
            pos += 1
            if escape == "u":
                code = read_hex(pos)
                pos += 4
                if 0xD800 <= code <= 0xDBFF and text.startswith("\\u", pos):
                    low = read_hex(pos + 2)
                    if 0xDC00 <= low <= 0xDFFF:
                        code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)
                        pos += 6
                parts.append(chr(code))
            elif escape in _ESCAPES:
                parts.append(_ESCAPES[escape])
            else:
                raise ValueError
            start = pos
        raise ValueError

    def read_value():
        nonlocal pos
        skip_whitespace()
        if pos == end:
            raise ValueError
        char = text[pos]
        if char == '"':
            return read_string()
        if char == "{" or char == "[":
            pos += 1
            container = {} if char == "{" else []
            stack.append((container, True))
            return container
        for literal, value in (("true", True), ("false", False), ("null", None)):
            if text.startswith(literal, pos):
                pos += len(literal)
                return value

        match = _NUMBER.match(text, pos)
        if match is None:
            raise ValueError
        pos = match.end()
        token = match.group()
        if "." in token or "e" in token or "E" in token:
            return float(token)
        try:
            return int(token)
        except ValueError:
            # Parse long integers in chunks if Python limits decimal conversion.
            negative = token.startswith("-")
            digits = token[1:] if negative else token
            value = 0
            for i in range(0, len(digits), 9):
                chunk = digits[i:i + 9]
                value = value * 10 ** len(chunk) + int(chunk)
            return -value if negative else value

    try:
        result = read_value()
        while stack:
            container, first = stack[-1]
            is_object = isinstance(container, dict)
            skip_whitespace()
            if consume("}" if is_object else "]"):
                stack.pop()
                continue
            if not first and not consume(","):
                raise ValueError

            stack[-1] = (container, False)
            if is_object:
                skip_whitespace()
                key = read_string()
                skip_whitespace()
                if not consume(":"):
                    raise ValueError
                container[key] = read_value()
            else:
                container.append(read_value())

        skip_whitespace()
        return result if pos == end else None
    except ValueError:
        return None
