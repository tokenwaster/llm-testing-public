import re


_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_HEX = re.compile(r"[0-9a-fA-F]{4}")
_ESCAPES = {
    '"': '"', "\\": "\\", "/": "/", "b": "\b",
    "f": "\f", "n": "\n", "r": "\r", "t": "\t",
}


def parse(text: str):
    if not isinstance(text, str):
        return None

    pos = 0
    end = len(text)

    def read_string():
        nonlocal pos
        pos += 1
        parts = []
        start = pos
        while pos < end:
            char = text[pos]
            pos += 1
            if char == '"':
                parts.append(text[start:pos - 1])
                return "".join(parts)
            if ord(char) < 32:
                raise ValueError
            if char != "\\":
                continue

            parts.append(text[start:pos - 1])
            if pos == end:
                raise ValueError
            escape = text[pos]
            pos += 1
            if escape in _ESCAPES:
                parts.append(_ESCAPES[escape])
            elif escape == "u":
                if not _HEX.match(text, pos):
                    raise ValueError
                code = int(text[pos:pos + 4], 16)
                pos += 4
                if 0xD800 <= code <= 0xDBFF and text.startswith("\\u", pos):
                    match = _HEX.match(text, pos + 2)
                    if match:
                        low = int(match.group(), 16)
                        if 0xDC00 <= low <= 0xDFFF:
                            code = 0x10000 + ((code - 0xD800) << 10) + low - 0xDC00
                            pos += 6
                parts.append(chr(code))
            else:
                raise ValueError
            start = pos
        raise ValueError

    def read_number():
        nonlocal pos
        match = _NUMBER.match(text, pos)
        if not match:
            raise ValueError
        token = match.group()
        pos = match.end()
        if "." in token or "e" in token or "E" in token:
            return float(token)
        if len(token) < 640:
            return int(token)

        # Convert long integers in chunks to avoid the decimal conversion limit.
        digits = token.lstrip("-")
        value = 0
        for offset in range(0, len(digits), 9):
            chunk = digits[offset:offset + 9]
            value = value * 10 ** len(chunk) + int(chunk)
        return -value if token[0] == "-" else value

    stack = []
    root = None
    key = None
    state = "value"

    try:
        while True:
            while pos < end and text[pos] in " \t\r\n":
                pos += 1
            if pos == end:
                return root if state == "done" else None
            char = text[pos]

            if state == "done":
                return None

            if state == "separator":
                closing = "]" if isinstance(stack[-1], list) else "}"
                if char == closing:
                    pos += 1
                    stack.pop()
                    state = "separator" if stack else "done"
                elif char == ",":
                    pos += 1
                    state = "value" if closing == "]" else "key"
                else:
                    return None
                continue

            if state in ("array_start", "object_start"):
                closing = "]" if state == "array_start" else "}"
                if char == closing:
                    pos += 1
                    stack.pop()
                    state = "separator" if stack else "done"
                    continue
                state = "value" if closing == "]" else "key"

            if state == "key":
                if char != '"':
                    return None
                key = read_string()
                state = "colon"
                continue

            if state == "colon":
                if char != ":":
                    return None
                pos += 1
                state = "value"
                continue

            if char == "[":
                value = []
                pos += 1
            elif char == "{":
                value = {}
                pos += 1
            elif char == '"':
                value = read_string()
            elif text.startswith("true", pos):
                value = True
                pos += 4
            elif text.startswith("false", pos):
                value = False
                pos += 5
            elif text.startswith("null", pos):
                value = None
                pos += 4
            else:
                value = read_number()

            if not stack:
                root = value
            elif isinstance(stack[-1], list):
                stack[-1].append(value)
            else:
                stack[-1][key] = value

            if char in "[{":
                stack.append(value)
                state = "array_start" if char == "[" else "object_start"
            else:
                state = "separator" if stack else "done"
    except ValueError:
        return None
