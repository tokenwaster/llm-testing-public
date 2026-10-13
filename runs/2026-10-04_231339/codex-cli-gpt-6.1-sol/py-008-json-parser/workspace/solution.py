import re

_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
_HEX = frozenset("0123456789abcdefABCDEF")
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
    if not isinstance(text, str):
        return None

    i = 0
    n = len(text)

    def skip_whitespace():
        nonlocal i
        while i < n and text[i] in " \t\r\n":
            i += 1

    def read_string():
        nonlocal i
        if i >= n or text[i] != '"':
            raise ValueError
        i += 1
        result = []

        while i < n:
            ch = text[i]
            i += 1

            if ch == '"':
                return "".join(result)
            if ord(ch) < 0x20:
                raise ValueError
            if ch != "\\":
                result.append(ch)
                continue

            if i >= n:
                raise ValueError
            escape = text[i]
            i += 1

            if escape in _ESCAPES:
                result.append(_ESCAPES[escape])
            elif escape == "u":
                digits = text[i:i + 4]
                if len(digits) != 4 or any(c not in _HEX for c in digits):
                    raise ValueError
                code = int(digits, 16)
                i += 4

                if 0xD800 <= code <= 0xDBFF and text[i:i + 2] == "\\u":
                    low_digits = text[i + 2:i + 6]
                    if (
                        len(low_digits) == 4
                        and all(c in _HEX for c in low_digits)
                    ):
                        low = int(low_digits, 16)
                        if 0xDC00 <= low <= 0xDFFF:
                            code = (
                                0x10000
                                + ((code - 0xD800) << 10)
                                + low - 0xDC00
                            )
                            i += 6
                result.append(chr(code))
            else:
                raise ValueError

        raise ValueError

    def read_value():
        nonlocal i
        skip_whitespace()
        if i >= n:
            raise ValueError

        ch = text[i]
        if ch == '"':
            return read_string(), None
        if ch == "{":
            i += 1
            return {}, "object"
        if ch == "[":
            i += 1
            return [], "array"

        for literal, value in (
            ("true", True),
            ("false", False),
            ("null", None),
        ):
            if text.startswith(literal, i):
                i += len(literal)
                return value, None

        match = _NUMBER.match(text, i)
        if match is None:
            raise ValueError
        token = match.group()
        i = match.end()
        if "." in token or "e" in token or "E" in token:
            return float(token), None

        # Chunk conversion also supports integers beyond Python's
        # configurable decimal-string conversion limit.
        negative = token.startswith("-")
        digits = token[1:] if negative else token
        value = 0
        for start in range(0, len(digits), 9):
            chunk = digits[start:start + 9]
            value = value * (10 ** len(chunk)) + int(chunk)
        return (-value if negative else value), None

    try:
        root, kind = read_value()
        stack = []
        if kind is not None:
            stack.append([root, kind, "first", None])

        while stack:
            frame = stack[-1]
            container, kind, state, key = frame
            skip_whitespace()
            if i >= n:
                raise ValueError
            ch = text[i]

            if kind == "object":
                if state in ("first", "key"):
                    if state == "first" and ch == "}":
                        i += 1
                        stack.pop()
                        continue
                    frame[3] = read_string()
                    frame[2] = "colon"
                    continue

                if state == "colon":
                    if ch != ":":
                        raise ValueError
                    i += 1
                    frame[2] = "value"
                    continue

                if state == "after":
                    if ch == "}":
                        i += 1
                        stack.pop()
                    elif ch == ",":
                        i += 1
                        frame[2] = "key"
                    else:
                        raise ValueError
                    continue

                value, child_kind = read_value()
                container[key] = value
                frame[2] = "after"
            else:
                if state == "first" and ch == "]":
                    i += 1
                    stack.pop()
                    continue

                if state == "after":
                    if ch == "]":
                        i += 1
                        stack.pop()
                    elif ch == ",":
                        i += 1
                        frame[2] = "value"
                    else:
                        raise ValueError
                    continue

                value, child_kind = read_value()
                container.append(value)
                frame[2] = "after"

            if child_kind is not None:
                stack.append([value, child_kind, "first", None])

        skip_whitespace()
        return root if i == n else None
    except (ValueError, OverflowError):
        return None
