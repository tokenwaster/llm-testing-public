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

    n = len(text)
    i = 0

    def skip_whitespace():
        nonlocal i
        while i < n and text[i] in " \t\r\n":
            i += 1

    def read_string():
        nonlocal i

        if i >= n or text[i] != '"':
            raise ValueError

        i += 1
        parts = []
        start = i

        while i < n:
            c = text[i]

            if c == '"':
                parts.append(text[start:i])
                i += 1
                return "".join(parts)

            if c == "\\":
                parts.append(text[start:i])
                i += 1

                if i >= n:
                    raise ValueError

                esc = text[i]
                i += 1

                if esc in _ESCAPES:
                    parts.append(_ESCAPES[esc])
                elif esc == "u":
                    digits = text[i:i + 4]
                    if len(digits) != 4 or any(d not in _HEX for d in digits):
                        raise ValueError

                    code = int(digits, 16)
                    i += 4

                    # Combine UTF-16 surrogate pairs into one Unicode character.
                    if 0xD800 <= code <= 0xDBFF and text.startswith("\\u", i):
                        low_digits = text[i + 2:i + 6]
                        if len(low_digits) == 4 and all(
                            d in _HEX for d in low_digits
                        ):
                            low = int(low_digits, 16)
                            if 0xDC00 <= low <= 0xDFFF:
                                code = (
                                    0x10000
                                    + ((code - 0xD800) << 10)
                                    + (low - 0xDC00)
                                )
                                i += 6

                    parts.append(chr(code))
                else:
                    raise ValueError

                start = i
            elif ord(c) < 0x20:
                raise ValueError
            else:
                i += 1

        raise ValueError

    def read_number():
        nonlocal i

        match = _NUMBER.match(text, i)
        if match is None:
            raise ValueError

        token = match.group()
        i = match.end()

        if "." in token or "e" in token or "E" in token:
            return float(token)

        try:
            return int(token)
        except ValueError:
            # Handle integers exceeding Python's decimal conversion limit.
            negative = token.startswith("-")
            digits = token[1:] if negative else token
            value = 0
            for pos in range(0, len(digits), 9):
                chunk = digits[pos:pos + 9]
                value = value * (10 ** len(chunk)) + int(chunk)
            return -value if negative else value

    # Each stack entry contains a container and its pending object key.
    # Using an explicit stack avoids recursion limits for deeply nested JSON.
    stack = []

    try:
        while True:
            skip_whitespace()

            if i >= n:
                return None

            c = text[i]

            if c == "{":
                i += 1
                skip_whitespace()
                obj = {}

                if i < n and text[i] == "}":
                    i += 1
                    value = obj
                else:
                    key = read_string()
                    skip_whitespace()
                    if i >= n or text[i] != ":":
                        return None
                    i += 1
                    stack.append((obj, key))
                    continue

            elif c == "[":
                i += 1
                skip_whitespace()
                arr = []

                if i < n and text[i] == "]":
                    i += 1
                    value = arr
                else:
                    stack.append((arr, None))
                    continue

            elif c == '"':
                value = read_string()

            elif c == "-" or "0" <= c <= "9":
                value = read_number()

            elif text.startswith("true", i):
                i += 4
                value = True

            elif text.startswith("false", i):
                i += 5
                value = False

            elif text.startswith("null", i):
                i += 4
                value = None

            else:
                return None

            # Attach the completed value to its parent, closing containers
            # as necessary until another value is required.
            while stack:
                container, key = stack[-1]

                if isinstance(container, list):
                    container.append(value)
                    closing = "]"
                else:
                    container[key] = value
                    closing = "}"

                skip_whitespace()

                if i >= n:
                    return None

                if text[i] == closing:
                    i += 1
                    stack.pop()
                    value = container
                    continue

                if text[i] != ",":
                    return None

                i += 1
                skip_whitespace()

                if isinstance(container, dict):
                    key = read_string()
                    skip_whitespace()
                    if i >= n or text[i] != ":":
                        return None
                    i += 1
                    stack[-1] = (container, key)

                break
            else:
                skip_whitespace()
                return value if i == n else None

    except (ValueError, OverflowError):
        return None
