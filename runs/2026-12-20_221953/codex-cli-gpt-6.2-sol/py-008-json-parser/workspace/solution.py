import re


_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_HEX = re.compile(r"[0-9a-fA-F]{4}")
_WHITESPACE = re.compile(r"[ \t\r\n]*")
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
_LITERALS = {"t": ("true", True), "f": ("false", False), "n": ("null", None)}


def parse(text: str):
    position = 0
    length = len(text)

    def skip_whitespace():
        nonlocal position
        position = _WHITESPACE.match(text, position).end()

    def read_string():
        nonlocal position
        if text[position:position + 1] != '"':
            raise ValueError

        position += 1
        characters = []
        while position < length:
            char = text[position]
            position += 1
            if char == '"':
                return "".join(characters)
            if char == "\\":
                escape = text[position:position + 1]
                position += 1
                if escape in _ESCAPES:
                    char = _ESCAPES[escape]
                elif escape == "u":
                    digits = _HEX.match(text, position)
                    if digits is None:
                        raise ValueError
                    codepoint = int(digits.group(), 16)
                    position = digits.end()

                    if 0xD800 <= codepoint <= 0xDBFF and text.startswith("\\u", position):
                        low_digits = _HEX.match(text, position + 2)
                        if low_digits is not None:
                            low = int(low_digits.group(), 16)
                            if 0xDC00 <= low <= 0xDFFF:
                                codepoint = (
                                    0x10000
                                    + ((codepoint - 0xD800) << 10)
                                    + (low - 0xDC00)
                                )
                                position = low_digits.end()
                    char = chr(codepoint)
                else:
                    raise ValueError
            elif ord(char) < 0x20:
                raise ValueError
            characters.append(char)
        raise ValueError

    def read_number():
        nonlocal position
        match = _NUMBER.match(text, position)
        if match is None:
            raise ValueError
        position = match.end()
        token = match.group()
        if "." in token or "e" in token or "E" in token:
            return float(token)
        try:
            return int(token)
        except ValueError:
            # Convert in chunks if Python caps the length of decimal conversions.
            negative = token.startswith("-")
            digits = token[1:] if negative else token
            value = 0
            for start in range(0, len(digits), 9):
                chunk = digits[start:start + 9]
                value = value * 10 ** len(chunk) + int(chunk)
            return -value if negative else value

    stack = []
    try:
        while True:
            skip_whitespace()
            parent = stack[-1][0] if stack else None
            if isinstance(parent, dict):
                key = read_string()
                skip_whitespace()
                if text[position:position + 1] != ":":
                    return None
                position += 1
                skip_whitespace()

            char = text[position:position + 1]
            closing = None
            if char == "{":
                value, closing = {}, "}"
                position += 1
            elif char == "[":
                value, closing = [], "]"
                position += 1
            elif char == '"':
                value = read_string()
            elif char in _LITERALS:
                literal, value = _LITERALS[char]
                if not text.startswith(literal, position):
                    return None
                position += len(literal)
            else:
                value = read_number()

            if isinstance(parent, dict):
                parent[key] = value
            elif isinstance(parent, list):
                parent.append(value)
            else:
                result = value

            if closing is not None:
                skip_whitespace()
                if text[position:position + 1] != closing:
                    stack.append((value, closing))
                    continue
                position += 1

            while stack:
                skip_whitespace()
                delimiter = text[position:position + 1]
                position += 1
                if delimiter == ",":
                    break
                if delimiter != stack[-1][1]:
                    return None
                stack.pop()
            else:
                skip_whitespace()
                return result if position == length else None
    except ValueError:
        return None
